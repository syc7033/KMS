#!/usr/bin/env bash
set -e

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

echo "=== KMS 系统启动 ==="

# 检查.env文件
if [ ! -f ".env" ]; then
    echo "错误: 未找到 .env 文件"
    echo "请复制 env.example 为 .env 并配置数据库连接"
    exit 1
fi

# 创建日志目录
mkdir -p logs
mkdir -p pids

# 启动后端
echo "启动后端 API..."
cd "$PROJECT_ROOT"
nohup python -m backend.app.main > logs/backend.out 2>&1 &
echo $! > pids/backend.pid
echo "后端 PID: $(cat pids/backend.pid)"

# 等待后端启动
sleep 2

# 启动采集器
echo "启动采集器..."
nohup python -m collector.collector > logs/collector.out 2>&1 &
echo $! > pids/collector.pid
echo "采集器 PID: $(cat pids/collector.pid)"

# 启动分析器（错峰5秒）
echo "启动分析器（延迟5秒）..."
nohup python -m analyzer.analyzer > logs/analyzer.out 2>&1 &
echo $! > pids/analyzer.pid
echo "分析器 PID: $(cat pids/analyzer.pid)"

echo ""
echo "=== 启动完成 ==="
echo "后端 API: http://localhost:8000"
echo "API文档: http://localhost:8000/docs"
echo ""
echo "查看日志:"
echo "  tail -f logs/backend.out"
echo "  tail -f logs/collector.log"
echo "  tail -f logs/analyzer.log"
echo ""
echo "停止系统: ./ops/stop.sh"
