from uuid import UUID

from app.core.exceptions import AppException
from app.core.logger import get_logger
from app.model.message import MessageRole
from app.repositories.conversation import ConversationRepository
from app.schemas.conversation import ConversationListItem, ConversationResponse

logger = get_logger(__name__)


class ConversationService:
    def __init__(self, repository: ConversationRepository) -> None:
        self.repository = repository

    def create(self, session_id: str, title: str | None = None) -> ConversationResponse:
        logger.debug("Creating new conversation", session_id=session_id)
        conv = self.repository.create(session_id=session_id, title=title)
        return ConversationResponse(
            id=str(conv.id),
            title=conv.title,
            msg_count=0,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
        )

    def get(self, conv_id: str) -> ConversationResponse:
        uid = self._parse_id(conv_id)
        conv = self.repository.get(uid)
        if not conv:
            raise AppException("Conversation not found", status_code=404)
        return ConversationResponse(
            id=str(conv.id),
            title=conv.title,
            msg_count=len(conv.messages),
            created_at=conv.created_at,
            updated_at=conv.updated_at,
        )

    def list(self, session_id: str, limit: int = 50, offset: int = 0) -> list[ConversationListItem]:
        logger.debug("Listing conversations", session_id=session_id, limit=limit, offset=offset)
        convs = self.repository.list(session_id=session_id, limit=limit, offset=offset)
        result = []
        for conv in convs:
            preview = next(
                (m.content[:80] for m in sorted(conv.messages, key=lambda x: x.created_at) if m.role == MessageRole.user),
                None
            )
            result.append(ConversationListItem(
                id=str(conv.id),
                title=conv.title or preview or "New chat",
                msg_count=len(conv.messages),
                preview=preview,
                last_activity=conv.updated_at,
                created_at=conv.created_at,
            ))
        return result

    def delete(self, conv_id: str) -> None:
        uid = self._parse_id(conv_id)
        if not self.repository.delete(uid):
            raise AppException("Conversation not found", status_code=404)
        logger.info("Conversation deleted", conv_id=conv_id)

    def verify_ownership(self, conv_id: str, session_id: str) -> bool:
        try:
            uid = UUID(conv_id)
        except ValueError:
            return False
        conv = self.repository.get(uid)
        return conv is not None and conv.session_id == session_id

    def touch(self, conv_id: str) -> None:
        uid = self._parse_id(conv_id)
        self.repository.touch(uid)

    def _parse_id(self, conv_id: str) -> UUID:
        try:
            return UUID(conv_id)
        except ValueError:
            raise AppException("Invalid conversation ID format", status_code=400)
