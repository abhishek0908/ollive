from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.exceptions import AppException
from app.core.logger import get_logger

logger = get_logger(__name__)


async def app_exception_handler(
    request: Request,
    exc: AppException
):
    logger.warning("App exception handled", message=exc.message, status_code=exc.status_code, path=str(request.url))

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.message,
            "data": None,
            "error_code": exc.error_code
        }
    )


async def generic_exception_handler(
    request: Request,
    exc: Exception
):
    logger.error("Unhandled exception", error=str(exc), path=str(request.url))

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Something went wrong",
            "data": None,
            "error_code": "INTERNAL_SERVER_ERROR"
        }
    )