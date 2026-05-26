from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import SQLModel, Field


class InferenceLog(SQLModel, table=True):
    __tablename__ = "inference_logs"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    correlation_id: str = Field(index=True)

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

    extra_data: Optional[str] = Field(default=None, description="JSON string of extra metadata")

    created_at: datetime = Field(default_factory=datetime.utcnow)
