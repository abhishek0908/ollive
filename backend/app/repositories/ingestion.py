from sqlmodel import Session, select

from app.core.logger import get_logger
from app.model.inference import InferenceLog

logger = get_logger(__name__)


class IngestionRepository:
    def __init__(self, session: Session) -> None:
        self.session = session
        logger.debug("IngestionRepository initialized")

    def create_log(self, data: dict) -> InferenceLog:
        logger.debug("Inserting inference log", correlation_id=data.get("correlation_id"))
        log = InferenceLog(**data)
        self.session.add(log)
        self.session.commit()
        self.session.refresh(log)
        logger.info("Inference log stored", log_id=str(log.id))
        return log

    def get_logs(self, correlation_id: str | None = None, limit: int = 50) -> list[InferenceLog]:
        logger.debug("Querying inference logs", correlation_id=correlation_id)
        query = select(InferenceLog).order_by(InferenceLog.created_at.desc())
        if correlation_id:
            query = query.where(InferenceLog.correlation_id == correlation_id)
        logs = self.session.exec(query.limit(limit)).all()
        logger.debug("Inference logs queried", count=len(logs))
        return logs
