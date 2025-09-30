@echo off
REM 启动前端服务 (Windows)
echo === 启动前端服务 ===

cd frontend

REM 检查 8080 端口是否被占用
netstat -ano | findstr :8080 | findstr LISTENING > nul
if %errorlevel% == 0 (
    echo 警告: 端口 8080 已被占用，正在清理...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8080 ^| findstr LISTENING') do (
        taskkill /F /PID %%a 2>nul
    )
    timeout /t 1 /nobreak > nul
)

REM 启动前端服务
echo 启动 HTTP 服务器...
start /B python -m http.server 8080

timeout /t 2 /nobreak > nul

echo.
echo === 前端服务已启动 ===
echo 浏览器访问: http://localhost:8080
echo 停止服务: ops\stop_frontend.bat
echo.
pause
