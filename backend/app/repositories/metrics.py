from datetime import datetime

from sqlmodel import Session, func, select

from app.core.logger import get_logger
from app.model.inference import InferenceLog

logger = get_logger(__name__)


class MetricsRepository:
    def __init__(self, session: Session) -> None:
        self.session = session
        logger.debug("MetricsRepository initialized")

    def get_logs_since(self, since: datetime) -> list[InferenceLog]:
        logger.debug("Fetching logs since", since=since.isoformat())
        return self.session.exec(
            select(InferenceLog)
            .where(InferenceLog.created_at >= since)
            .order_by(InferenceLog.created_at.asc())
        ).all()

    def get_logs_since_desc(self, since: datetime, limit: int = 200) -> list[InferenceLog]:
        logger.debug("Fetching logs since (desc)", since=since.isoformat(), limit=limit)
        return self.session.exec(
            select(InferenceLog)
            .where(InferenceLog.created_at >= since)
            .order_by(InferenceLog.created_at.desc())
            .limit(limit)
        ).all()

    def count_total_since(self, since: datetime) -> int:
        logger.debug("Counting total logs since", since=since.isoformat())
        return self.session.exec(
            select(func.count()).select_from(InferenceLog).where(InferenceLog.created_at >= since)
        ).one()

    def count_errors_since(self, since: datetime) -> int:
        logger.debug("Counting error logs since", since=since.isoformat())
        return self.session.exec(
            select(func.count()).select_from(InferenceLog)
            .where(InferenceLog.created_at >= since, InferenceLog.status == "error")
        ).one()
