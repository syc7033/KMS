#!/usr/bin/env bash

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

echo "=== KMS 系统停止 ==="

# 停止后端
if [ -f "pids/backend.pid" ]; then
    PID=$(cat pids/backend.pid)
    if kill -0 "$PID" 2>/dev/null; then
        echo "停止后端 (PID: $PID)..."
        kill "$PID"
    fi
    rm -f pids/backend.pid
fi

# 停止采集器
if [ -f "pids/collector.pid" ]; then
    PID=$(cat pids/collector.pid)
    if kill -0 "$PID" 2>/dev/null; then
        echo "停止采集器 (PID: $PID)..."
        kill "$PID"
    fi
    rm -f pids/collector.pid
fi

# 停止分析器
if [ -f "pids/analyzer.pid" ]; then
    PID=$(cat pids/analyzer.pid)
    if kill -0 "$PID" 2>/dev/null; then
        echo "停止分析器 (PID: $PID)..."
        kill "$PID"
    fi
    rm -f pids/analyzer.pid
fi

echo "=== 停止完成 ==="
