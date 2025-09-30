@echo off
REM KMS 系统停止脚本 (Windows)
echo === KMS 系统停止 (Windows) ===

REM 停止所有 Python KMS 进程
echo 正在停止所有 KMS 服务...

REM 查找并杀掉相关进程
taskkill /F /FI "WINDOWTITLE eq python -m backend.app.main*" 2>nul
taskkill /F /FI "WINDOWTITLE eq python -m collector.collector*" 2>nul
taskkill /F /FI "WINDOWTITLE eq python -m analyzer.analyzer*" 2>nul

REM 备用方法：通过端口杀掉后端
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000 ^| findstr LISTENING') do (
    taskkill /F /PID %%a 2>nul
)

REM 清理 PID 文件
if exist "pids" (
    del /Q pids\*.pid 2>nul
)

echo.
echo === 停止完成 ===
pause
