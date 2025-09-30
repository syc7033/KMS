# KMS 系统启动/停止命令速查表

## 📦 一键操作（推荐）

### macOS / Linux

#### 启动所有后端服务（后端API + 采集器 + 分析器）
```bash
bash ops/start.sh
```

#### 停止所有后端服务
```bash
bash ops/stop.sh
```

#### 启动前端服务
```bash
bash ops/start_frontend.sh
```

#### 停止前端服务
```bash
bash ops/stop_frontend.sh
```

### Windows

#### 启动所有后端服务（后端API + 采集器 + 分析器）
```batch
REM 在项目根目录双击或运行
ops\start.bat
```

#### 停止所有后端服务
```batch
ops\stop.bat
```

#### 启动前端服务
```batch
ops\start_frontend.bat
```

#### 停止前端服务
```batch
ops\stop_frontend.bat
```

---

## 🔧 单独控制各个服务

### 1️⃣ 后端 API

#### 启动后端

**macOS / Linux:**
```bash
# 方式1：后台运行
nohup python -m backend.app.main > logs/backend.out 2>&1 &
echo $! > pids/backend.pid

# 方式2：前台运行（可以直接看日志）
python -m backend.app.main
```

**Windows:**
```batch
REM 后台运行
start /B python -m backend.app.main > logs\backend.out 2>&1

REM 前台运行
python -m backend.app.main
```

#### 停止后端

**macOS / Linux:**
```bash
# 使用PID文件停止
kill $(cat pids/backend.pid)
rm -f pids/backend.pid

# 或直接杀掉进程
lsof -ti:8000 | xargs kill -9
```

**Windows:**
```batch
REM 通过端口杀掉进程
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000 ^| findstr LISTENING') do taskkill /F /PID %%a
```

#### 查看后端日志

**macOS / Linux:**
```bash
tail -f logs/backend.out
```

**Windows:**
```batch
type logs\backend.out
REM 或实时查看（需要安装 Get-Content）
powershell Get-Content logs\backend.out -Wait
```

---

### 2️⃣ 采集器

#### 启动采集器

**macOS / Linux:**
```bash
# 后台运行
nohup python -m collector.collector > logs/collector.out 2>&1 &
echo $! > pids/collector.pid

# 前台运行
python -m collector.collector
```

**Windows:**
```batch
REM 后台运行
start /B python -m collector.collector > logs\collector.out 2>&1

REM 前台运行
python -m collector.collector
```

#### 停止采集器

**macOS / Linux:**
```bash
kill $(cat pids/collector.pid)
rm -f pids/collector.pid
```

**Windows:**
```batch
REM 使用 taskkill
taskkill /F /FI "WINDOWTITLE eq python -m collector.collector*"
```

#### 查看采集器日志

**macOS / Linux:**
```bash
tail -f logs/collector.log
```

**Windows:**
```batch
type logs\collector.log
REM 或实时查看
powershell Get-Content logs\collector.log -Wait
```

---

### 3️⃣ 分析器

#### 启动分析器

**macOS / Linux:**
```bash
# 后台运行
nohup python -m analyzer.analyzer > logs/analyzer.out 2>&1 &
echo $! > pids/analyzer.pid

# 前台运行
python -m analyzer.analyzer
```

**Windows:**
```batch
REM 后台运行
start /B python -m analyzer.analyzer > logs\analyzer.out 2>&1

REM 前台运行
python -m analyzer.analyzer
```

#### 停止分析器

**macOS / Linux:**
```bash
kill $(cat pids/analyzer.pid)
rm -f pids/analyzer.pid
```

**Windows:**
```batch
REM 使用 taskkill
taskkill /F /FI "WINDOWTITLE eq python -m analyzer.analyzer*"
```

#### 查看分析器日志

**macOS / Linux:**
```bash
tail -f logs/analyzer.log
```

**Windows:**
```batch
type logs\analyzer.log
REM 或实时查看
powershell Get-Content logs\analyzer.log -Wait
```

---

### 4️⃣ 前端服务

#### 启动前端（HTTP服务器）

**macOS / Linux:**
```bash
# 使用一键脚本
bash ops/start_frontend.sh

# 或手动启动
cd frontend
nohup python -m http.server 8080 > /dev/null 2>&1 &
echo $! > ../pids/frontend.pid

# 或前台运行（可以看到访问日志）
python -m http.server 8080
```

**Windows:**
```batch
REM 使用一键脚本
ops\start_frontend.bat

REM 或手动启动
cd frontend
start /B python -m http.server 8080

REM 或前台运行
python -m http.server 8080
```

#### 访问前端

**macOS / Linux:**
```bash
# 在浏览器打开
open http://localhost:8080
```

**Windows:**
```batch
REM 在浏览器打开
start http://localhost:8080
```

或直接在浏览器地址栏输入：`http://localhost:8080`

#### 停止前端

**macOS / Linux:**
```bash
# 使用一键脚本
bash ops/stop_frontend.sh

# 或手动停止
kill $(cat pids/frontend.pid)
rm -f pids/frontend.pid

# 或直接杀掉端口进程
lsof -ti:8080 | xargs kill -9

# 或按 Ctrl+C（前台运行时）
```

**Windows:**
```batch
REM 使用一键脚本
ops\stop_frontend.bat

REM 或手动停止
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8080 ^| findstr LISTENING') do taskkill /F /PID %%a

REM 或按 Ctrl+C（前台运行时）
```

---

## 🔍 检查服务状态

### 查看所有KMS进程

**macOS / Linux:**
```bash
ps aux | grep -E "python -m (backend|collector|analyzer)" | grep -v grep
```

**Windows:**
```batch
REM 查看所有 Python 进程
tasklist | findstr python

REM 或详细查看
wmic process where "name='python.exe'" get ProcessId,CommandLine
```

### 查看端口占用

**macOS / Linux:**
```bash
# 检查后端API端口（8000）
lsof -i:8000

# 检查前端端口（8080）
lsof -i:8080
```

**Windows:**
```batch
REM 检查后端API端口（8000）
netstat -ano | findstr :8000

REM 检查前端端口（8080）
netstat -ano | findstr :8080
```

### 测试后端API是否正常

**macOS / Linux:**
```bash
curl http://localhost:8000/health
```

**Windows:**
```batch
REM 使用 curl（Windows 10+ 内置）
curl http://localhost:8000/health

REM 或使用 PowerShell
powershell Invoke-WebRequest -Uri http://localhost:8000/health
```

### 查看最新采集的数据

**macOS / Linux:**
```bash
curl "http://localhost:8000/metrics?page=1&page_size=5"
```

**Windows:**
```batch
curl "http://localhost:8000/metrics?page=1&page_size=5"
```

---

## 🚀 完整启动流程（从零开始）

### macOS / Linux

```bash
# 1. 确保在项目根目录
cd /path/to/TeamAssignDemo

# 2. 启动后端服务（API + 采集器 + 分析器）
bash ops/start.sh

# 3. 启动前端服务
bash ops/start_frontend.sh

# 4. 在浏览器打开
open http://localhost:8080        # 前端
open http://localhost:8000/docs   # API文档
```

### Windows

```batch
REM 1. 确保在项目根目录
cd C:\path\to\TeamAssignDemo

REM 2. 启动后端服务（API + 采集器 + 分析器）
ops\start.bat

REM 3. 启动前端服务
ops\start_frontend.bat

REM 4. 在浏览器打开
start http://localhost:8080       
start http://localhost:8000/docs  
```

---

## 🛑 完整停止流程

### macOS / Linux

```bash
# 1. 停止后端服务
bash ops/stop.sh

# 2. 停止前端服务
bash ops/stop_frontend.sh

# 3. 清理PID文件（可选）
rm -f pids/*.pid
```

### Windows

```batch
REM 1. 停止后端服务
ops\stop.bat

REM 2. 停止前端服务
ops\stop_frontend.bat

REM 3. 清理PID文件（可选）
del /Q pids\*.pid
```

---

## 📊 实时监控命令

### 同时查看所有日志
```bash
# 打开多个终端窗口，分别运行：
tail -f logs/backend.out    # 终端1
tail -f logs/collector.log  # 终端2
tail -f logs/analyzer.log   # 终端3
```

### 一次性查看最新状态
```bash
echo "=== 后端状态 ==="
curl -s http://localhost:8000/health | python -m json.tool

echo -e "\n=== 最新采集数据 ==="
curl -s "http://localhost:8000/metrics?page=1&page_size=1" | python -m json.tool

echo -e "\n=== 最新告警 ==="
curl -s "http://localhost:8000/alerts?page=1&page_size=3" | python -m json.tool

echo -e "\n=== 运行中的进程 ==="
ps aux | grep -E "python -m (backend|collector|analyzer)" | grep -v grep
```

---

## ⚙️ 高级操作

### 重启单个服务
```bash
# 重启后端API
kill $(cat pids/backend.pid)
sleep 1
nohup python -m backend.app.main > logs/backend.out 2>&1 &
echo $! > pids/backend.pid

# 重启采集器
kill $(cat pids/collector.pid)
sleep 1
nohup python -m collector.collector > logs/collector.out 2>&1 &
echo $! > pids/collector.pid
```

### 修改采集周期（通过API）
```bash
# 修改为30秒采集一次
curl -X PUT "http://localhost:8000/config" \
  -H "Content-Type: application/json" \
  -d '{"updates": {"collect_interval_sec": "30"}}'
```

### 修改告警阈值
```bash
# 修改CPU阈值为90%
curl -X PUT "http://localhost:8000/config" \
  -H "Content-Type: application/json" \
  -d '{"updates": {"threshold_cpu": "90"}}'
```

---

## 🐛 故障排查

### 服务启动失败

**macOS / Linux:**
```bash
# 1. 查看错误日志
cat logs/backend.out
cat logs/collector.log
cat logs/analyzer.log

# 2. 检查端口是否被占用
lsof -i:8000
lsof -i:8080

# 3. 检查数据库连接
mysql -h 127.0.0.1 -u kms -p123456 kms
```

**Windows:**
```batch
REM 1. 查看错误日志
type logs\backend.out
type logs\collector.log
type logs\analyzer.log

REM 2. 检查端口是否被占用
netstat -ano | findstr :8000
netstat -ano | findstr :8080

REM 3. 检查数据库连接
mysql -h 127.0.0.1 -u kms -p123456 kms
```

### 清理并重启所有服务

**macOS / Linux:**
```bash
# 停止所有服务
bash ops/stop.sh
bash ops/stop_frontend.sh

# 清理日志
rm -f logs/*.log logs/*.out

# 重新启动
bash ops/start.sh
bash ops/start_frontend.sh
```

**Windows:**
```batch
REM 停止所有服务
ops\stop.bat
ops\stop_frontend.bat

REM 清理日志
del /Q logs\*.log logs\*.out

REM 重新启动
ops\start.bat
ops\start_frontend.bat
```

---

## 📝 快捷脚本（可选）

你可以把以下内容保存为 `ops/start_frontend.sh`：

```bash
#!/usr/bin/env bash
cd "$(dirname "$0")/../frontend"
echo "启动前端服务..."
python -m http.server 8080 &
echo $! > ../pids/frontend.pid
echo "✅ 前端已启动: http://localhost:8080"
```

使用方法：
```bash
chmod +x ops/start_frontend.sh
bash ops/start_frontend.sh
```
