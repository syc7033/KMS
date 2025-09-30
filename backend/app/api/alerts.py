from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from datetime import datetime
from backend.app.db.session import get_db
from backend.app.models import Alert
from backend.app.schemas.alerts import AlertResponse

router = APIRouter()


@router.get("/alerts", response_model=List[AlertResponse])
def get_alerts(
    metric_type: Optional[str] = Query(None),
    alert_level: Optional[str] = Query(None),
    start_time: Optional[datetime] = Query(None),
    end_time: Optional[datetime] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    查询告警数据
    - metric_type: 指标类型筛选（cpu/memory/bandwidth/disk_io）
    - alert_level: 告警级别筛选（轻度/中度/严重）
    - start_time: 开始时间（UTC）
    - end_time: 结束时间（UTC）
    - page: 页码
    - page_size: 每页数量
    """
    query = db.query(Alert)
    
    # 构建筛选条件
    filters = []
    if metric_type:
        filters.append(Alert.metric_type == metric_type)
    if alert_level:
        filters.append(Alert.alert_level == alert_level)
    if start_time:
        filters.append(Alert.timestamp >= start_time)
    if end_time:
        filters.append(Alert.timestamp <= end_time)
    
    if filters:
        query = query.filter(and_(*filters))
    
    # 排序和分页
    query = query.order_by(Alert.timestamp.desc())
    offset = (page - 1) * page_size
    alerts = query.offset(offset).limit(page_size).all()
    
    return alerts
