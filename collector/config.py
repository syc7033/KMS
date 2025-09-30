from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict


class CollectorSettings(BaseSettings):
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    db_host: str = Field(default="127.0.0.1")
    db_port: int = Field(default=3306)
    db_user: str = Field(default="kms")
    db_password: str = Field(default="kms_password")
    db_name: str = Field(default="kms")
    
    host_id: str = Field(default="localhost")
    collector_interval: int = Field(default=60)
    
    log_level: str = Field(default="INFO")
    log_dir: str = Field(default="logs")


settings = CollectorSettings()
