#!/usr/bin/env bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "=== 停止前端服务 ==="

# 停止前端服务
if [ -f "$PROJECT_ROOT/pids/frontend.pid" ]; then
    PID=$(cat "$PROJECT_ROOT/pids/frontend.pid")
    if kill -0 "$PID" 2>/dev/null; then
        echo "停止前端 (PID: $PID)..."
        kill "$PID" 2>/dev/null || true
    fi
    rm -f "$PROJECT_ROOT/pids/frontend.pid"
fi

# 确保清理8080端口
lsof -ti:8080 | xargs kill -9 2>/dev/null || true

echo "✅ 前端服务已停止"
