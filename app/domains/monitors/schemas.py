from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime
from uuid import UUID

class MonitorBase(BaseModel):
    name: str
    url: HttpUrl
    interval: int = 60
    is_active: bool = True

class MonitorCreate(MonitorBase):
    pass

class MonitorUpdate(BaseModel):
    name: Optional[str] = None
    url: Optional[HttpUrl] = None
    interval: Optional[int] = None
    is_active: Optional[bool] = None

class MonitorResponse(MonitorBase):
    id: UUID
    last_status: Optional[int] = None
    last_checked: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True
