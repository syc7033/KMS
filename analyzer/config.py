from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict


class AnalyzerSettings(BaseSettings):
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
    
    log_level: str = Field(default="INFO")
    log_dir: str = Field(default="logs")
    
    # 分析器配置
    analyzer_interval: int = Field(default=60)
    analyzer_delay: int = Field(default=5)  # 错峰延迟


settings = AnalyzerSettings()
