from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from datetime import datetime
from backend.app.db.session import get_db
from backend.app.models import Metric
from backend.app.schemas.metrics import MetricResponse

router = APIRouter()


@router.get("/metrics", response_model=List[MetricResponse])
def get_metrics(
    host_id: Optional[str] = Query(None),
    start_time: Optional[datetime] = Query(None),
    end_time: Optional[datetime] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    查询指标数据
    - host_id: 主机ID筛选
    - start_time: 开始时间（UTC）
    - end_time: 结束时间（UTC）
    - page: 页码
    - page_size: 每页数量
    """
    query = db.query(Metric)
    
    # 构建筛选条件
    filters = []
    if host_id:
        filters.append(Metric.host_id == host_id)
    if start_time:
        filters.append(Metric.timestamp >= start_time)
    if end_time:
        filters.append(Metric.timestamp <= end_time)
    
    if filters:
        query = query.filter(and_(*filters))
    
    # 排序和分页
    query = query.order_by(Metric.timestamp.desc())
    offset = (page - 1) * page_size
    metrics = query.offset(offset).limit(page_size).all()
    
    return metrics
