from uuid import UUID

from sqlmodel import select

from app.core.logger import get_logger
from app.model.message import Message, MessageRole

logger = get_logger(__name__)


class ChatRepository:

    def __init__(self, session):
        self.session = session
        logger.debug("ChatRepository initialized")

    def create_message(self, conversation_id: UUID, role: MessageRole, content: str) -> Message:
        logger.debug("Creating message", conv_id=str(conversation_id), role=role)
        message = Message(conversation_id=conversation_id, role=role, content=content)
        self.session.add(message)
        self.session.commit()
        self.session.refresh(message)
        logger.debug("Message created", message_id=str(message.id))
        return message

    def get_messages(self, conversation_id: UUID, limit: int = 6) -> list[Message]:
        logger.debug("Fetching recent messages", conv_id=str(conversation_id), limit=limit)
        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
        )
        messages = self.session.exec(statement).all()
        logger.debug("Messages fetched", count=len(messages))
        return list(reversed(messages))

    def get_all_messages(self, conversation_id: UUID, limit: int = 10, offset: int = 0) -> list[Message]:
        logger.debug("Fetching all messages", conv_id=str(conversation_id), limit=limit, offset=offset)
        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        messages = self.session.exec(statement).all()
        logger.debug("All messages fetched", count=len(messages))
        return list(reversed(messages))
