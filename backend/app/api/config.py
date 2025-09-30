from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.app.db.session import get_db
from backend.app.models import MetadataKV
from backend.app.schemas.config import ConfigItem, ConfigUpdateRequest

router = APIRouter()


@router.get("/config", response_model=List[ConfigItem])
def get_config(db: Session = Depends(get_db)):
    """获取所有配置"""
    configs = db.query(MetadataKV).all()
    return configs


@router.put("/config")
def update_config(
    request: ConfigUpdateRequest,
    db: Session = Depends(get_db)
):
    """更新配置"""
    updated = []
    for key, value in request.updates.items():
        config = db.query(MetadataKV).filter(MetadataKV.config_key == key).first()
        if config:
            config.config_value = value
            updated.append(key)
        else:
            # 如果配置不存在，创建新的
            new_config = MetadataKV(config_key=key, config_value=value)
            db.add(new_config)
            updated.append(key)
    
    try:
        db.commit()
        return {
            "success": True,
            "updated": updated
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
