#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT/frontend"

echo "=== 启动前端服务 ==="

# 检查8080端口是否被占用
if lsof -Pi :8080 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "⚠️  端口 8080 已被占用，正在清理..."
    lsof -ti:8080 | xargs kill -9 2>/dev/null || true
    sleep 1
fi

# 启动前端服务
nohup python -m http.server 8080 > /dev/null 2>&1 &
echo $! > "$PROJECT_ROOT/pids/frontend.pid"

sleep 1

echo ""
echo "✅ 前端服务已启动"
echo "📱 浏览器访问: http://localhost:8080"
echo "🔧 停止服务: bash ops/stop_frontend.sh"
echo ""
