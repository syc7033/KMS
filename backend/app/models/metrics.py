from sqlalchemy import String, Float, BigInteger, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from backend.app.models.metadata_kv import Base


class Metric(Base):
    __tablename__ = "metrics"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    host_id: Mapped[str] = mapped_column(String(64), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    cpu_usage: Mapped[float] = mapped_column(Float, nullable=False)
    memory_usage: Mapped[float] = mapped_column(Float, nullable=False)
    disk_usage: Mapped[float] = mapped_column(Float, nullable=False)
    net_bandwidth: Mapped[int] = mapped_column(BigInteger, nullable=False)
    disk_io: Mapped[int] = mapped_column(BigInteger, nullable=False)
    
    __table_args__ = (
        Index('idx_host_time', 'host_id', 'timestamp'),
    )
