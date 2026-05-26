from uuid import UUID

from sqlmodel import select

from app.core.logger import get_logger
from app.model.conversation import Conversation
from app.model.message import Message

logger = get_logger(__name__)


class ConversationRepository:
    def __init__(self, session):
        self.session = session
        logger.debug("ConversationRepository initialized")

    def create(self, session_id: str, title: str | None = None) -> Conversation:
        logger.debug("Creating conversation")
        conv = Conversation(session_id=session_id, title=title[:200] if title else None)
        self.session.add(conv)
        self.session.commit()
        self.session.refresh(conv)
        logger.info("Conversation created", conv_id=str(conv.id), session_id=session_id)
        return conv

    def get(self, conv_id: UUID) -> Conversation | None:
        conv = self.session.get(Conversation, conv_id)
        if not conv:
            logger.warning("Conversation not found", conv_id=str(conv_id))
        return conv

    def list(self, session_id: str, limit: int = 50, offset: int = 0) -> list[Conversation]:
        logger.debug("Listing conversations", session_id=session_id, limit=limit, offset=offset)
        return self.session.exec(
            select(Conversation)
            .where(Conversation.session_id == session_id)
            .order_by(Conversation.updated_at.desc())
            .limit(limit)
            .offset(offset)
        ).all()

    def update_title(self, conv_id: UUID, title: str) -> Conversation | None:
        conv = self.get(conv_id)
        if not conv:
            return None
        conv.title = title[:200]
        self.session.add(conv)
        self.session.commit()
        self.session.refresh(conv)
        logger.debug("Conversation title updated", conv_id=str(conv_id))
        return conv

    def touch(self, conv_id: UUID) -> None:
        from datetime import datetime
        conv = self.get(conv_id)
        if conv:
            conv.updated_at = datetime.utcnow()
            self.session.add(conv)
            self.session.commit()

    def delete(self, conv_id: UUID) -> bool:
        logger.info("Deleting conversation", conv_id=str(conv_id))
        conv = self.get(conv_id)
        if not conv:
            return False
        self.session.delete(conv)
        self.session.commit()
        logger.info("Conversation deleted", conv_id=str(conv_id))
        return True
