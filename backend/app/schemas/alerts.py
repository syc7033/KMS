from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class AlertResponse(BaseModel):
    id: int
    metric_type: str
    value: float
    threshold: float
    alert_level: str
    timestamp: datetime
    description: Optional[str] = None

    class Config:
        from_attributes = True


class AlertsQueryParams(BaseModel):
    metric_type: Optional[str] = None
    alert_level: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=100, ge=1, le=1000)
