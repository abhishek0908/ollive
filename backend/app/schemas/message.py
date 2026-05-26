from datetime import datetime

from pydantic import BaseModel

from app.model.message import MessageRole


class MessageResponse(BaseModel):
    id: str
    role: MessageRole
    content: str
    created_at: datetime
