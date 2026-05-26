import os
import time
from collections.abc import AsyncGenerator
from typing import Any

from openai import APIStatusError, AsyncOpenAI, AsyncStream
from openai.types.chat import ChatCompletion, ChatCompletionChunk

from .base import InferenceMeta, LLMMessage, LLMProvider


class OpenRouterProvider(LLMProvider):
    provider_name = "openrouter"

    def __init__(self, api_key: str | None = None) -> None:
        self.client = AsyncOpenAI(
            api_key=api_key or os.environ.get("OPENROUTER_API_KEY", ""),
            base_url=os.environ.get("OPENROUTER_BASE_URL") or "https://openrouter.ai/api/v1",
        )

    async def generate(
        self,
        messages: list[LLMMessage],
        model: str = "openai/gpt-4o",
        max_tokens: int = 1024,
        **kwargs: Any,
    ) -> tuple[str, InferenceMeta]:
        start = time.perf_counter()
        try:
            response: ChatCompletion = await self.client.chat.completions.create(
                model=model,
                messages=[{"role": m.role, "content": m.content} for m in messages],
                max_tokens=max_tokens,
                stream=False,
                **kwargs,
            )
        except APIStatusError as e:
            if e.response.status_code == 402:
                raise RuntimeError("OpenRouter insufficient credits. Top up at https://openrouter.ai/settings/credits") from e
            raise

        latency = (time.perf_counter() - start) * 1000
        usage = response.usage
        meta = InferenceMeta(
            model=response.model,
            latency_ms=round(latency, 2),
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
            total_tokens=usage.total_tokens if usage else 0,
        )
        return response.choices[0].message.content or "", meta

    async def stream(
        self,
        messages: list[LLMMessage],
        model: str = "openai/gpt-4o",
        max_tokens: int = 1024,
        **kwargs: Any,
    ) -> AsyncGenerator[str, None]:
        start = time.perf_counter()
        try:
            stream: AsyncStream[ChatCompletionChunk] = await self.client.chat.completions.create(
                model=model,
                messages=[{"role": m.role, "content": m.content} for m in messages],
                max_tokens=max_tokens,
                stream=True,
                **kwargs,
            )
        except APIStatusError as e:
            if e.response.status_code == 402:
                raise RuntimeError("OpenRouter insufficient credits.") from e
            raise

        collected: list[str] = []
        first_token_time: float | None = None
        async for chunk in stream:
            delta = chunk.choices[0].delta if chunk.choices else None
            if delta and delta.content:
                if first_token_time is None:
                    first_token_time = time.perf_counter()
                collected.append(delta.content)
                yield delta.content

        total_latency = (time.perf_counter() - start) * 1000
        ttft = ((first_token_time - start) * 1000) if first_token_time else total_latency
        full = "".join(collected)
        self.last_meta = InferenceMeta(
            model=model,
            latency_ms=round(total_latency, 2),
            ttft_ms=round(ttft, 2),
            completion_tokens=max(1, len(full) // 4),
            total_tokens=max(1, len(full) // 4),
        )
