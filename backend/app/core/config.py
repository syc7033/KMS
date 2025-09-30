from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict

class Settings(BaseSettings):
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"  # 忽略 .env 中的额外字段
    )
    
    app_env: str = Field(default="dev")
    db_host: str = Field(default="127.0.0.1")
    db_port: int = Field(default=3306)
    db_user: str = Field(default="kms")
    db_password: str = Field(default="kms_password")
    db_name: str = Field(default="kms")
    api_host: str = Field(default="0.0.0.0")
    api_port: int = Field(default=8000)

settings = Settings()
