from datetime import datetime

from pydantic import BaseModel


class ConversationCreate(BaseModel):
    title: str | None = None


class ConversationResponse(BaseModel):
    id: str
    title: str | None
    msg_count: int
    created_at: datetime
    updated_at: datetime


class ConversationListItem(BaseModel):
    id: str
    title: str
    msg_count: int
    preview: str | None
    last_activity: datetime
    created_at: datetime
