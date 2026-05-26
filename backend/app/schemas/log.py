from typing import Any, Dict, Optional

from sqlmodel import SQLModel


class LogRequest(SQLModel):
    correlation_id: str
    provider: str
    model: str
    latency_ms: float
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    request_preview: str = ""
    response_preview: str = ""
    status: str
    error_message: Optional[str] = None
    extra_data: Optional[Dict[str, Any]] = None


class LogResponse(SQLModel):
    message: str
