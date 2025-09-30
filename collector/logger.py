import logging
from logging.handlers import TimedRotatingFileHandler
import os
from collector.config import settings


def setup_logger(name: str) -> logging.Logger:
    """设置日志记录器：INFO级别，按天滚动，保留7天"""
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, settings.log_level.upper()))
    
    # 创建日志目录
    os.makedirs(settings.log_dir, exist_ok=True)
    
    # 文件处理器：按天滚动，保留7天
    file_handler = TimedRotatingFileHandler(
        filename=os.path.join(settings.log_dir, f"{name}.log"),
        when="midnight",
        interval=1,
        backupCount=7,
        encoding="utf-8"
    )
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    
    # 格式化
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger
