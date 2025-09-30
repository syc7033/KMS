@echo off
REM 停止前端服务 (Windows)
echo === 停止前端服务 ===

REM 查找并杀掉 8080 端口的进程
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8080 ^| findstr LISTENING') do (
    echo 停止进程 PID: %%a
    taskkill /F /PID %%a 2>nul
)

if exist "..\pids\frontend.pid" (
    del /Q ..\pids\frontend.pid
)

echo.
echo === 前端服务已停止 ===
pause
