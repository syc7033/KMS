@echo off
REM KMS 系统启动脚本 (Windows)
echo === KMS 系统启动 (Windows) ===

REM 检查 .env 文件
if not exist ".env" (
    echo 错误: 未找到 .env 文件
    echo 请复制 ops\env.example 为 .env 并配置数据库连接
    pause
    exit /b 1
)

REM 创建必要目录
if not exist "logs" mkdir logs
if not exist "pids" mkdir pids

REM 启动后端 API
echo 启动后端 API...
start /B python -m backend.app.main > logs\backend.out 2>&1

REM 等待2秒
timeout /t 2 /nobreak > nul

REM 启动采集器
echo 启动采集器...
start /B python -m collector.collector > logs\collector.out 2>&1

REM 启动分析器（延迟5秒）
echo 启动分析器（延迟5秒）...
start /B python -m analyzer.analyzer > logs\analyzer.out 2>&1

echo.
echo === 启动完成 ===
echo 后端 API: http://localhost:8000
echo API文档: http://localhost:8000/docs
echo.
echo 查看日志:
echo   type logs\backend.out
echo   type logs\collector.log
echo   type logs\analyzer.log
echo.
echo 停止系统: ops\stop.bat
echo.
pause
