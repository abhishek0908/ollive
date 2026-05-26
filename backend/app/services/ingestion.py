from app.core.exceptions import AppException
from app.core.logger import get_logger
from app.repositories.ingestion import IngestionRepository
from app.schemas.log import LogRequest
from app.schemas.metrics import LogEntry

logger = get_logger(__name__)


class IngestionService:
    def __init__(self, repository: IngestionRepository) -> None:
        self.repository = repository

    def process_log(self, request: LogRequest) -> dict:
        if not request.correlation_id:
            logger.warning("process_log called without correlation_id")
            raise AppException("correlation_id is required", status_code=400)
        if not request.status:
            logger.warning("process_log called without status")
            raise AppException("status is required", status_code=400)

        logger.debug("Processing log entry", correlation_id=request.correlation_id, model=request.model, status=request.status)
        data = request.model_dump(exclude_none=True)
        try:
            log = self.repository.create_log(data)
        except Exception as e:
            logger.error("Failed to store log", error=str(e))
            raise AppException(f"Failed to store log: {str(e)}", status_code=500)

        logger.info("Log entry stored", log_id=str(log.id))
        return {"id": str(log.id)}

    def get_logs(self, correlation_id: str | None = None) -> list[LogEntry]:
        logger.debug("Retrieving logs", correlation_id=correlation_id)
        try:
            logs = self.repository.get_logs(correlation_id=correlation_id)
        except Exception as e:
            logger.error("Failed to retrieve logs", error=str(e))
            raise AppException(f"Failed to retrieve logs: {str(e)}", status_code=500)

        logger.debug("Logs retrieved", count=len(logs))
        return [
            LogEntry(
                id=str(l.id),
                correlation_id=l.correlation_id,
                model=l.model,
                provider=l.provider,
                latency_ms=l.latency_ms,
                tokens={
                    "prompt": l.prompt_tokens,
                    "completion": l.completion_tokens,
                    "total": l.total_tokens,
                },
                status=l.status,
                error=l.error_message,
                created_at=l.created_at.isoformat(),
            )
            for l in logs
        ]
