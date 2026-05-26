from fastapi import Depends, Header
from sqlmodel import Session

from app.core.config import settings
from app.core.logger import get_logger
from app.db.database import engine
from app.repositories.chat import ChatRepository
from app.repositories.conversation import ConversationRepository
from app.repositories.ingestion import IngestionRepository
from app.repositories.metrics import MetricsRepository
from app.llm_sdk import LoggingClient
from app.services.chat import ChatService
from app.services.conversation import ConversationService
from app.services.ingestion import IngestionService
from app.services.metrics import MetricsService

logger = get_logger(__name__)


def get_session_id(x_session_id: str = Header(default="")) -> str:
    return x_session_id


def get_session():
    with Session(engine) as session:
        logger.debug("DB session created")
        yield session
        logger.debug("DB session closed")


def get_chat_repository(session: Session = Depends(get_session)) -> ChatRepository:
    return ChatRepository(session)


def get_llm_client() -> LoggingClient:
    return LoggingClient(
        api_key=settings.openrouter_api_key or None,
        model=settings.llm_model,
        ingestion_url=settings.ingestion_url,
    )


def get_chat_service(
    repository: ChatRepository = Depends(get_chat_repository),
    llm: LoggingClient = Depends(get_llm_client),
) -> ChatService:
    return ChatService(repository, llm=llm)


def get_conversation_repository(session: Session = Depends(get_session)) -> ConversationRepository:
    return ConversationRepository(session)


def get_conversation_service(repository: ConversationRepository = Depends(get_conversation_repository)) -> ConversationService:
    return ConversationService(repository)


def get_ingestion_repository(session: Session = Depends(get_session)) -> IngestionRepository:
    return IngestionRepository(session)


def get_ingestion_service(repository: IngestionRepository = Depends(get_ingestion_repository)) -> IngestionService:
    return IngestionService(repository)


def get_metrics_repository(session: Session = Depends(get_session)) -> MetricsRepository:
    return MetricsRepository(session)


def get_metrics_service(repository: MetricsRepository = Depends(get_metrics_repository)) -> MetricsService:
    return MetricsService(repository)
