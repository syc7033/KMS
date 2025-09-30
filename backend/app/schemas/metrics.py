from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class MetricResponse(BaseModel):
    id: int
    host_id: str
    timestamp: datetime
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    net_bandwidth: int
    disk_io: int

    class Config:
        from_attributes = True


class MetricsQueryParams(BaseModel):
    host_id: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=100, ge=1, le=1000)
