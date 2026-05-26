from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from dataclasses import dataclass
from typing import Any


@dataclass
class LLMMessage:
    role: str
    content: str


@dataclass
class InferenceMeta:
    model: str
    latency_ms: float
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    ttft_ms: float | None = None


class LLMProvider(ABC):
    provider_name: str = ""
    last_meta: InferenceMeta | None = None

    @abstractmethod
    async def generate(
        self,
        messages: list[LLMMessage],
        model: str = "",
        max_tokens: int = 1024,
        **kwargs: Any,
    ) -> tuple[str, InferenceMeta]:
        ...

    @abstractmethod
    async def stream(
        self,
        messages: list[LLMMessage],
        model: str = "",
        max_tokens: int = 1024,
        **kwargs: Any,
    ) -> AsyncGenerator[str, None]:
        ...

    async def close(self) -> None:
        pass
