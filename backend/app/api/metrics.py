from fastapi import APIRouter, Depends, Query

from app.deps import get_metrics_service
from app.services.metrics import MetricsService
from app.core.logger import get_logger
from app.core.response_format import ApiResponse

logger = get_logger(__name__)
router = APIRouter()


@router.get("/metrics")
def get_metrics(
    hours: int = Query(24, ge=1, le=8760),
    bucket: str = Query("hour", regex="^(hour|minute)$"),
    service: MetricsService = Depends(get_metrics_service),
):
    logger.info("Metrics requested", hours=hours)
    data = service.get_all(hours, bucket)
    return ApiResponse(success=True, message="Metrics retrieved", data=data)
