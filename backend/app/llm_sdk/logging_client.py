from collections.abc import AsyncGenerator
from typing import Any

import os

import httpx

from app.core.logger import get_logger
from app.core.pii import redact

from .base import LLMMessage
from .providers.base import InferenceMeta
from .providers.factory import get_provider

logger = get_logger(__name__)

_http_client: httpx.AsyncClient | None = None


def _get_http() -> httpx.AsyncClient:
    global _http_client
    if _http_client is None:
        _http_client = httpx.AsyncClient(timeout=int(os.environ.get("HTTP_TIMEOUT", "5")))
    return _http_client


class LoggingClient:
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        provider: str = "openrouter",
        ingestion_url: str | None = None,
        enable_pii_redaction: bool = True,
    ) -> None:
        self.model = model
        self.provider = get_provider(provider, api_key=api_key)
        self.ingestion_url = ingestion_url or os.environ.get("INGESTION_URL") or "http://localhost:8000/logs"
        self._pii = enable_pii_redaction
        logger.debug("LoggingClient initialized", provider=provider, model=model, pii_enabled=enable_pii_redaction)

    async def generate(
        self,
        messages: list[LLMMessage],
        correlation_id: str = "",
        model: str | None = None,
        max_tokens: int = 1024,
        **kwargs: Any,
    ) -> str:
        model = model or self.model
        logger.info("LLM generate called", correlation_id=correlation_id, model=model)

    async def stream(
        self,
        messages: list[LLMMessage],
        correlation_id: str = "",
        model: str | None = None,
        max_tokens: int = 1024,
        **kwargs: Any,
    ) -> AsyncGenerator[str, None]:
        model = model or self.model
        logger.info("LLM stream called", correlation_id=correlation_id, model=model)
        msgs = self._redact(messages) if self._pii else messages
        request_preview = self._preview(msgs)
        collected: list[str] = []

        try:
            async for token in self.provider.stream(
                messages=msgs, model=model, max_tokens=max_tokens, **kwargs
            ):
                collected.append(token)
                yield token

            full_text = "".join(collected)
            meta = self.provider.last_meta or InferenceMeta(model=model, latency_ms=0)
            logger.info("LLM stream succeeded", correlation_id=correlation_id, latency_ms=meta.latency_ms, tokens=len(full_text))

            await self._log(correlation_id, meta, request_preview, full_text, "success")

        except Exception as e:
            logger.error("LLM stream failed", correlation_id=correlation_id, error=str(e))
            await self._log(correlation_id, InferenceMeta(model=model, latency_ms=0),
                           request_preview, "", "error", str(e))
            raise

    async def _log(
        self,
        correlation_id: str,
        meta: InferenceMeta,
        request_preview: str,
        response_text: str,
        status: str,
        error_message: str = "",
    ) -> None:
        payload = {
            "correlation_id": correlation_id,
            "provider": self.provider.provider_name,
            "model": meta.model,
            "latency_ms": meta.latency_ms,
            "prompt_tokens": meta.prompt_tokens,
            "completion_tokens": meta.completion_tokens,
            "total_tokens": meta.total_tokens,
            "request_preview": request_preview[:500],
            "response_preview": response_text[:200],
            "status": status,
            "error_message": error_message or None,
        }
        try:
            await _get_http().post(self.ingestion_url, json=payload)
            logger.debug("Inference log ingested", correlation_id=correlation_id, status=status)
        except Exception as e:
            logger.warning("Failed to ingest inference log", error=str(e))

    def _redact(self, messages: list[LLMMessage]) -> list[LLMMessage]:
        logger.debug("Redacting PII from LLM messages", count=len(messages))
        return [LLMMessage(role=m.role, content=redact(m.content)) for m in messages]

    def _preview(self, messages: list[LLMMessage], max_chars: int = 500) -> str:
        text = " ".join(f"{m.role}: {m.content}" for m in messages)
        return text[:max_chars]

    async def close(self) -> None:
        logger.debug("Closing LoggingClient")
        await self.provider.close()
