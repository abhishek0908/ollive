from collections.abc import AsyncGenerator
from dataclasses import dataclass

from app.model.message import MessageRole


@dataclass
class LLMMessage:
    role: MessageRole
    content: str


class LLMClient:
    async def generate(
        self,
        messages: list[LLMMessage],
        model: str = "openai/gpt-4o",
        max_tokens: int = 1024,
        **kwargs,
    ) -> str: ...

    async def stream(
        self,
        messages: list[LLMMessage],
        model: str = "openai/gpt-4o",
        max_tokens: int = 1024,
        **kwargs,
    ) -> AsyncGenerator[str, None]: ...
