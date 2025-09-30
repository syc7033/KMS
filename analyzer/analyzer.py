import time
from datetime import datetime, timezone, timedelta
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from analyzer.config import settings
from analyzer.logger import setup_logger

logger = setup_logger("analyzer")


class MetricsAnalyzer:
    def __init__(self):
        self.interval = settings.analyzer_interval
        self.delay = settings.analyzer_delay
        
        # 数据库连接
        DATABASE_URL = (
            f"mysql+pymysql://{settings.db_user}:{settings.db_password}"
            f"@{settings.db_host}:{settings.db_port}/{settings.db_name}"
        )
        self.engine = create_engine(DATABASE_URL, pool_pre_ping=True)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
        # 阈值配置（从数据库加载）
        self.thresholds = {}
        self.alert_states = {}  # 用于跟踪告警状态，避免重复告警
        
        logger.info(f"分析器初始化完成 - Interval: {self.interval}s, Delay: {self.delay}s")
    
    def load_thresholds(self):
        """从数据库加载阈值配置"""
        try:
            session = self.SessionLocal()
            result = session.execute(text("SELECT config_key, config_value FROM metadata"))
            
            for row in result:
                key = row[0]
                value = float(row[1])
                
                if key == 'threshold_cpu':
                    self.thresholds['cpu'] = value
                elif key == 'threshold_memory':
                    self.thresholds['memory'] = value
                elif key == 'threshold_bandwidth':
                    self.thresholds['bandwidth'] = value
                elif key == 'threshold_disk_io':
                    self.thresholds['disk_io'] = value
            
            session.close()
            logger.info(f"阈值加载完成: {self.thresholds}")
        except Exception as e:
            logger.error(f"加载阈值失败: {e}")
            # 使用默认值
            self.thresholds = {
                'cpu': 80,
                'memory': 80,
                'bandwidth': 70,
                'disk_io': 70
            }
    
    def get_alert_level(self, value, threshold):
        """根据阈值计算告警级别"""
        if value > threshold * 1.5:
            return "严重"
        elif value > threshold * 1.3:
            return "中度"
        elif value > threshold * 1.1:
            return "轻度"
        else:
            return None
    
    def check_recovery(self, value, threshold):
        """检查是否恢复（低于阈值的90%）"""
        return value < threshold * 0.9
    
    def analyze_latest_metrics(self):
        """分析最新的指标数据"""
        try:
            session = self.SessionLocal()
            
            # 获取最近的指标数据（每个host的最新一条）
            sql = """
                SELECT m1.* FROM metrics m1
                INNER JOIN (
                    SELECT host_id, MAX(timestamp) as max_time
                    FROM metrics
                    WHERE timestamp >= :since
                    GROUP BY host_id
                ) m2 ON m1.host_id = m2.host_id AND m1.timestamp = m2.max_time
            """
            
            since = datetime.now(timezone.utc) - timedelta(minutes=2)
            result = session.execute(text(sql), {'since': since})
            
            alerts_to_create = []
            
            for row in result:
                host_id = row.host_id
                timestamp = row.timestamp
                
                # 检查CPU
                if 'cpu' in self.thresholds:
                    cpu_usage = row.cpu_usage
                    level = self.get_alert_level(cpu_usage, self.thresholds['cpu'])
                    
                    if level:
                        alerts_to_create.append({
                            'metric_type': 'cpu',
                            'value': cpu_usage,
                            'threshold': self.thresholds['cpu'],
                            'alert_level': level,
                            'timestamp': timestamp,
                            'description': f"主机 {host_id} CPU使用率 {cpu_usage:.1f}% 超过阈值 {self.thresholds['cpu']}%"
                        })
                    elif self.check_recovery(cpu_usage, self.thresholds['cpu']):
                        # 如果之前有告警，现在恢复了
                        if (host_id, 'cpu') in self.alert_states:
                            logger.info(f"主机 {host_id} CPU使用率已恢复正常: {cpu_usage:.1f}%")
                            del self.alert_states[(host_id, 'cpu')]
                
                # 检查内存
                if 'memory' in self.thresholds:
                    memory_usage = row.memory_usage
                    level = self.get_alert_level(memory_usage, self.thresholds['memory'])
                    
                    if level:
                        alerts_to_create.append({
                            'metric_type': 'memory',
                            'value': memory_usage,
                            'threshold': self.thresholds['memory'],
                            'alert_level': level,
                            'timestamp': timestamp,
                            'description': f"主机 {host_id} 内存使用率 {memory_usage:.1f}% 超过阈值 {self.thresholds['memory']}%"
                        })
                    elif self.check_recovery(memory_usage, self.thresholds['memory']):
                        if (host_id, 'memory') in self.alert_states:
                            logger.info(f"主机 {host_id} 内存使用率已恢复正常: {memory_usage:.1f}%")
                            del self.alert_states[(host_id, 'memory')]
                
                # 检查带宽（转换为百分比，这里简化处理）
                # 实际应用中需要根据网卡最大带宽计算百分比
                # 这里假设 100MB/s 为100%
                if 'bandwidth' in self.thresholds:
                    net_bandwidth = row.net_bandwidth
                    # 简化：假设1GB/s为满载
                    bandwidth_percent = (net_bandwidth / (1024 * 1024 * 1024)) * 100
                    level = self.get_alert_level(bandwidth_percent, self.thresholds['bandwidth'])
                    
                    if level:
                        alerts_to_create.append({
                            'metric_type': 'bandwidth',
                            'value': net_bandwidth,
                            'threshold': self.thresholds['bandwidth'],
                            'alert_level': level,
                            'timestamp': timestamp,
                            'description': f"主机 {host_id} 网络带宽 {net_bandwidth} B/s 超过阈值"
                        })
                
                # 检查磁盘IO（类似带宽处理）
                if 'disk_io' in self.thresholds:
                    disk_io = row.disk_io
                    # 简化：假设500MB/s为满载
                    disk_io_percent = (disk_io / (500 * 1024 * 1024)) * 100
                    level = self.get_alert_level(disk_io_percent, self.thresholds['disk_io'])
                    
                    if level:
                        alerts_to_create.append({
                            'metric_type': 'disk_io',
                            'value': disk_io,
                            'threshold': self.thresholds['disk_io'],
                            'alert_level': level,
                            'timestamp': timestamp,
                            'description': f"主机 {host_id} 磁盘IO {disk_io} B/s 超过阈值"
                        })
            
            # 批量插入告警
            if alerts_to_create:
                for alert in alerts_to_create:
                    insert_sql = text("""
                        INSERT INTO alerts 
                        (metric_type, value, threshold, alert_level, timestamp, description)
                        VALUES (:metric_type, :value, :threshold, :alert_level, :timestamp, :description)
                    """)
                    session.execute(insert_sql, alert)
                    logger.warning(f"生成告警: {alert['description']} [{alert['alert_level']}]")
                
                session.commit()
            
            session.close()
            
        except Exception as e:
            logger.error(f"分析指标失败: {e}")
    
    def cleanup_old_metrics(self):
        """清理30天前的指标数据"""
        try:
            session = self.SessionLocal()
            cutoff_date = datetime.now(timezone.utc) - timedelta(days=30)
            
            delete_sql = text("DELETE FROM metrics WHERE timestamp < :cutoff_date")
            result = session.execute(delete_sql, {'cutoff_date': cutoff_date})
            deleted_count = result.rowcount
            
            session.commit()
            session.close()
            
            if deleted_count > 0:
                logger.info(f"清理了 {deleted_count} 条超过30天的历史数据")
        except Exception as e:
            logger.error(f"清理历史数据失败: {e}")
    
    def run(self):
        """主循环"""
        logger.info("分析器启动")
        
        # 初始延迟，与采集器错峰
        time.sleep(self.delay)
        
        last_cleanup = datetime.now()
        
        while True:
            try:
                # 加载最新阈值
                self.load_thresholds()
                
                # 分析指标
                self.analyze_latest_metrics()
                
                # 每天执行一次清理
                if (datetime.now() - last_cleanup).days >= 1:
                    self.cleanup_old_metrics()
                    last_cleanup = datetime.now()
                
                # 等待下一个周期
                time.sleep(self.interval)
                
            except KeyboardInterrupt:
                logger.info("分析器停止")
                break
            except Exception as e:
                logger.error(f"分析循环异常: {e}")
                time.sleep(5)


if __name__ == "__main__":
    analyzer = MetricsAnalyzer()
    analyzer.run()
