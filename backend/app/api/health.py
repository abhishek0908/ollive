from fastapi import APIRouter

from app.core.logger import get_logger
from app.core.response_format import ApiResponse

logger = get_logger(__name__)
router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    logger.debug("Health check requested")
    return ApiResponse(success=True, message="Service is healthy", data={"status": "ok"})
