from collections.abc import AsyncGenerator
from uuid import UUID

from app.core.exceptions import AppException
from app.core.logger import get_logger
from app.llm_sdk import LLMMessage, LoggingClient
from app.model.message import MessageRole
from app.repositories.chat import ChatRepository
from app.schemas.message import MessageResponse

logger = get_logger(__name__)
SYSTEM_PROMPT = "You are a helpful AI assistant. Keep responses concise and clear."


class ChatService:
    def __init__(self, repository: ChatRepository, llm: LoggingClient | None = None) -> None:
        self.repository = repository
        self.llm = llm

    def _build_context(self, conversation_id: UUID, message: str) -> list[LLMMessage]:
        if not message:
            logger.warning("Missing message in build_context")
            raise AppException("Message is required", status_code=400)

        logger.debug("Building chat context", conv_id=str(conversation_id))
        self.repository.create_message(conversation_id=conversation_id, role=MessageRole.user, content=message)
        history = self.repository.get_messages(conversation_id, limit=6)

        messages = [LLMMessage(role=MessageRole.system, content=SYSTEM_PROMPT)]
        for m in history:
            messages.append(LLMMessage(role=m.role, content=m.content))
        logger.debug("Context built", conv_id=str(conversation_id), history_size=len(history))
        return messages

    async def process_chat(self, conversation_id: UUID, message: str) -> str:
        logger.info("Processing chat", conv_id=str(conversation_id))
        ctx = self._build_context(conversation_id, message)

        try:
            response = await self.llm.generate(messages=ctx, correlation_id=str(conversation_id))
        except Exception as e:
            logger.error("LLM generation failed", conv_id=str(conversation_id), error=str(e))
            raise AppException(f"LLM generation failed: {str(e)}", status_code=502)

        self.repository.create_message(conversation_id=conversation_id, role=MessageRole.assistant, content=response)
        logger.info("Chat response stored", conv_id=str(conversation_id))
        return response

    def get_history(self, conversation_id: UUID, limit: int = 10, offset: int = 0) -> list[MessageResponse]:
        logger.debug("Retrieving chat history", conv_id=str(conversation_id), limit=limit, offset=offset)
        messages = self.repository.get_all_messages(conversation_id, limit=limit, offset=offset)
        return [
            MessageResponse(id=str(m.id), role=m.role, content=m.content, created_at=m.created_at)
            for m in messages
        ]

    async def process_chat_stream(self, conversation_id: UUID, message: str) -> AsyncGenerator[str, None]:
        logger.info("Processing chat stream", conv_id=str(conversation_id))
        ctx = self._build_context(conversation_id, message)

        full = ""
        try:
            async for token in self.llm.stream(messages=ctx, correlation_id=str(conversation_id)):
                full += token
                yield token
        except Exception as e:
            logger.error("LLM stream failed", conv_id=str(conversation_id), error=str(e))
            raise AppException(f"LLM stream failed: {str(e)}", status_code=502)
        finally:
            if full:
                self.repository.create_message(conversation_id=conversation_id, role=MessageRole.assistant, content=full)
                logger.info("Chat stream complete", conv_id=str(conversation_id), tokens=len(full))
