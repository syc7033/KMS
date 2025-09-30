import psutil
import time
import platform
from datetime import datetime, timezone
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from collector.config import settings
from collector.logger import setup_logger

logger = setup_logger("collector")


class MetricsCollector:
    def __init__(self):
        self.host_id = settings.host_id
        self.interval = settings.collector_interval
        
        # 数据库连接
        DATABASE_URL = (
            f"mysql+pymysql://{settings.db_user}:{settings.db_password}"
            f"@{settings.db_host}:{settings.db_port}/{settings.db_name}"
        )
        self.engine = create_engine(DATABASE_URL, pool_pre_ping=True)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
        # 网络带宽计算用
        self.last_net_io = None
        self.last_net_time = None
        
        logger.info(f"采集器初始化完成 - Host: {self.host_id}, Interval: {self.interval}s")
    
    def load_config_from_db(self):
        """从数据库加载配置（metadata 表优先级最高）"""
        try:
            session = self.SessionLocal()
            result = session.execute(
                text("SELECT config_key, config_value FROM metadata WHERE config_key = 'collect_interval_sec'")
            )
            row = result.fetchone()
            if row:
                new_interval = int(row[1])
                if 10 <= new_interval <= 600:
                    if new_interval != self.interval:
                        logger.info(f"更新采集周期: {self.interval}s -> {new_interval}s")
                        self.interval = new_interval
            session.close()
        except Exception as e:
            logger.error(f"加载配置失败: {e}")
    
    def collect_metrics(self):
        """采集系统指标"""
        try:
            # CPU使用率（百分比）
            cpu_usage = psutil.cpu_percent(interval=1)
            
            # 内存使用率（百分比）
            memory = psutil.virtual_memory()
            memory_usage = memory.percent
            
            # 磁盘使用率（百分比）- 跨平台支持
            if platform.system() == 'Windows':
                disk = psutil.disk_usage('C:\\')  # Windows 使用 C 盘
            else:
                disk = psutil.disk_usage('/')     # Unix 系统使用根目录
            disk_usage = disk.percent
            
            # 网络带宽（bytes/s）
            net_io = psutil.net_io_counters()
            current_time = time.time()
            
            if self.last_net_io and self.last_net_time:
                time_delta = current_time - self.last_net_time
                bytes_sent = net_io.bytes_sent - self.last_net_io.bytes_sent
                bytes_recv = net_io.bytes_recv - self.last_net_io.bytes_recv
                net_bandwidth = int((bytes_sent + bytes_recv) / time_delta)
            else:
                net_bandwidth = 0
            
            self.last_net_io = net_io
            self.last_net_time = current_time
            
            # 磁盘IO（bytes/s）
            disk_io_counters = psutil.disk_io_counters()
            if hasattr(self, 'last_disk_io') and self.last_disk_io:
                time_delta = current_time - self.last_disk_time
                read_bytes = disk_io_counters.read_bytes - self.last_disk_io.read_bytes
                write_bytes = disk_io_counters.write_bytes - self.last_disk_io.write_bytes
                disk_io = int((read_bytes + write_bytes) / time_delta)
            else:
                disk_io = 0
            
            self.last_disk_io = disk_io_counters
            self.last_disk_time = current_time
            
            return {
                'cpu_usage': cpu_usage,
                'memory_usage': memory_usage,
                'disk_usage': disk_usage,
                'net_bandwidth': net_bandwidth,
                'disk_io': disk_io
            }
        except Exception as e:
            logger.error(f"采集指标失败: {e}")
            return None
    
    def save_to_db(self, metrics):
        """保存到数据库，失败重试3次"""
        for attempt in range(3):
            try:
                session = self.SessionLocal()
                timestamp = datetime.now(timezone.utc)
                
                sql = text("""
                    INSERT INTO metrics 
                    (host_id, timestamp, cpu_usage, memory_usage, disk_usage, net_bandwidth, disk_io)
                    VALUES (:host_id, :timestamp, :cpu_usage, :memory_usage, :disk_usage, :net_bandwidth, :disk_io)
                """)
                session.execute(sql, {
                    'host_id': self.host_id,
                    'timestamp': timestamp,
                    'cpu_usage': metrics['cpu_usage'],
                    'memory_usage': metrics['memory_usage'],
                    'disk_usage': metrics['disk_usage'],
                    'net_bandwidth': metrics['net_bandwidth'],
                    'disk_io': metrics['disk_io']
                })
                session.commit()
                session.close()
                
                logger.info(
                    f"指标已保存 - CPU: {metrics['cpu_usage']:.1f}%, "
                    f"内存: {metrics['memory_usage']:.1f}%, "
                    f"磁盘: {metrics['disk_usage']:.1f}%, "
                    f"网络: {metrics['net_bandwidth']} B/s, "
                    f"磁盘IO: {metrics['disk_io']} B/s"
                )
                return True
            except Exception as e:
                logger.error(f"保存失败 (尝试 {attempt + 1}/3): {e}")
                if attempt < 2:
                    time.sleep(1)
        
        logger.error("保存失败，已达最大重试次数")
        return False
    
    def run(self):
        """主循环"""
        logger.info("采集器启动")
        
        while True:
            try:
                # 从数据库加载最新配置
                self.load_config_from_db()
                
                # 采集指标
                metrics = self.collect_metrics()
                
                if metrics:
                    # 保存到数据库
                    self.save_to_db(metrics)
                
                # 等待下一个周期
                time.sleep(self.interval)
                
            except KeyboardInterrupt:
                logger.info("采集器停止")
                break
            except Exception as e:
                logger.error(f"采集循环异常: {e}")
                time.sleep(5)


if __name__ == "__main__":
    collector = MetricsCollector()
    collector.run()
