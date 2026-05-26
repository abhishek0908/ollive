from typing import Any

from pydantic import BaseModel


class ApiResponse(BaseModel):

    success: bool

    message: str

    data: Any = None

    error_code: str | None = None