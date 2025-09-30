# KMS - 关键生产指标实时监测与动态预警系统

基于 Python + FastAPI + Vue + ECharts 的系统监控与预警平台。

## 功能特性

- ✅ **实时采集**：使用 psutil 采集 CPU、内存、磁盘、网络、IO 等指标
- ✅ **智能告警**：支持轻度/中度/严重三级告警，可动态配置阈值
- ✅ **可视化大屏**：ECharts 实时趋势图表，10s 自动刷新
- ✅ **RESTful API**：完整的后端接口，支持历史查询与配置管理
- ✅ **日志管理**：按天滚动，保留7天，INFO级别
- ✅ **一键启停**：提供便捷的运维脚本

## 系统架构

```
├── backend/        # FastAPI 后端
├── collector/      # 指标采集器
├── analyzer/       # 分析与告警引擎
├── frontend/       # Vue + ECharts 前端
└── ops/            # 运维脚本与SQL
```

## 快速开始

> 💡 **首次部署？** 请查看 **[完整部署指南 (DEPLOYMENT.md)](DEPLOYMENT.md)**，包含详细的系统安装、配置和故障排查步骤。

### 1. 环境准备

**系统要求：**
- Python 3.9+
- MySQL 5.7+
- macOS / Linux / Windows

**安装 Python 依赖：**
```bash
pip install -r backend/requirements.txt
```

### 2. 数据库初始化

**创建数据库用户：**
```bash
mysql -u root -p
```

```sql
CREATE USER 'kms'@'localhost' IDENTIFIED BY 'kms_password';
GRANT ALL PRIVILEGES ON kms.* TO 'kms'@'localhost';
FLUSH PRIVILEGES;
```

**执行建表脚本：**
```bash
bash ops/setup.sql
```

### 3. 配置环境变量

```bash
cp ops/env.example .env
```

编辑 `.env` 文件，配置数据库连接：
```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=kms
DB_PASSWORD=kms_password
DB_NAME=kms

COLLECTOR_INTERVAL=60
HOST_ID=localhost

LOG_LEVEL=INFO
LOG_DIR=logs

API_HOST=0.0.0.0
API_PORT=8000
```

### 4. 启动系统

**一键启动：**
```bash
bash ops/start.sh
```

这将依次启动：
- 后端 API (http://localhost:8000)
- 采集器（60s周期）
- 分析器（60s周期，延迟5s错峰）

**查看日志：**
```bash
tail -f logs/backend.out
tail -f logs/collector.log
tail -f logs/analyzer.log
```

### 5. 启动前端

**一键启动前端服务：**
```bash
bash ops/start_frontend.sh
```

然后在浏览器访问：http://localhost:8080

**或者手动启动：**
```bash
cd frontend
python -m http.server 8080
```

### 6. 停止系统

**停止后端服务：**
```bash
bash ops/stop.sh
```

**停止前端服务：**
```bash
bash ops/stop_frontend.sh
```

**或停止所有服务：**
```bash
bash ops/stop.sh
bash ops/stop_frontend.sh
```

## API 文档

启动后端后，访问交互式 API 文档：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 主要接口

- `GET /health` - 健康检查
- `GET /config` - 获取系统配置
- `PUT /config` - 更新系统配置（如采集周期、阈值）
- `GET /metrics` - 查询指标数据（支持时间范围、分页）
- `GET /alerts` - 查询告警记录（支持级别筛选、分页）

### 示例：查询最近10条指标

```bash
curl "http://localhost:8000/metrics?page=1&page_size=10"
```

### 示例：更新CPU阈值为90%

```bash
curl -X PUT "http://localhost:8000/config" \
  -H "Content-Type: application/json" \
  -d '{"updates": {"threshold_cpu": "90"}}'
```

## 配置说明

### 采集周期配置

- 范围：10–600秒
- 默认：60秒
- 修改方式：
  1. 通过 API 更新 `collect_interval_sec`
  2. 修改 `.env` 中的 `COLLECTOR_INTERVAL`
  3. 直接修改数据库 `metadata` 表

### 阈值配置

默认阈值：
- CPU：80%
- 内存：80%
- 网络带宽：70% (基于1GB/s)
- 磁盘IO：70% (基于500MB/s)

告警分级：
- 轻度：> 阈值 × 1.1
- 中度：> 阈值 × 1.3
- 严重：> 阈值 × 1.5
- 恢复：< 阈值 × 0.9

## 数据库表结构

### metrics（指标表）
```sql
- id (PK)
- host_id
- timestamp (UTC)
- cpu_usage (%)
- memory_usage (%)
- disk_usage (%)
- net_bandwidth (bytes/s)
- disk_io (bytes/s)
```

### metadata（配置表）
```sql
- id (PK)
- config_key
- config_value
```

### alerts（告警表）
```sql
- id (PK)
- metric_type
- value
- threshold
- alert_level
- timestamp (UTC)
- description
```

## 日志管理

- 位置：`logs/` 目录
- 级别：INFO
- 滚动：按天
- 保留：7天

日志文件：
- `backend.out` - 后端输出
- `collector.log` - 采集器日志
- `analyzer.log` - 分析器日志

## 性能指标

- 页面首屏加载：< 2s
- 实时卡片更新：< 3s（10s轮询）
- 告警生成延迟：< 10s（端到端）
- 数据保留：30天（自动清理）

## 故障排查

### 问题：采集器无法启动
```bash
# 检查数据库连接
mysql -h 127.0.0.1 -u kms -p kms

# 查看采集器日志
tail -f logs/collector.log
```

### 问题：前端无法获取数据
```bash
# 检查后端是否运行
curl http://localhost:8000/health

# 检查 CORS 配置
# backend/app/main.py 中已配置允许所有来源
```

### 问题：告警未生成
```bash
# 查看分析器日志
tail -f logs/analyzer.log

# 检查阈值配置
curl http://localhost:8000/config
```

## 技术栈

- **后端**：FastAPI + SQLAlchemy + MySQL
- **采集器**：psutil + Python logging
- **分析器**：Python + 定时调度
- **前端**：Vue 3 + ECharts + Axios
- **数据库**：MySQL 8.0

## 项目文档

- 📘 [完整部署指南 (DEPLOYMENT.md)](DEPLOYMENT.md) - **新用户必读**
- 📖 [系统架构文档](.cursor/rules/SystemArchitecture.md)
- ⚙️ [命令速查表 (COMMANDS.md)](COMMANDS.md)
- ✅ [任务清单](.cursor/rules/TaskList.md)

## 许可证

MIT License

---

**开发团队** | 2025