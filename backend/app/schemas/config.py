from pydantic import BaseModel
from typing import Dict


class ConfigItem(BaseModel):
    config_key: str
    config_value: str

    class Config:
        from_attributes = True


class ConfigUpdateRequest(BaseModel):
    updates: Dict[str, str]
