from fastapi import APIRouter, Depends

from app.deps import get_ingestion_service
from app.schemas.log import LogRequest
from app.services.ingestion import IngestionService
from app.core.logger import get_logger
from app.core.response_format import ApiResponse

logger = get_logger(__name__)
router = APIRouter()


@router.post("/logs")
async def create_log(
    request: LogRequest,
    service: IngestionService = Depends(get_ingestion_service),
):
    logger.info("Log creation requested", correlation_id=request.correlation_id, model=request.model)
    result = service.process_log(request)
    logger.debug("Log stored", log_id=result.get("id"))
    return ApiResponse(success=True, message="Log stored successfully", data=result)


@router.get("/logs")
async def get_logs(
    correlation_id: str | None = None,
    service: IngestionService = Depends(get_ingestion_service),
):
    logger.info("Logs retrieval requested", correlation_id=correlation_id)
    logs = service.get_logs(correlation_id=correlation_id)
    logger.debug("Logs returned", count=len(logs))
    return ApiResponse(success=True, message="Logs retrieved", data=logs)
