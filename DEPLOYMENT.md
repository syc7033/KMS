# KMS 系统完整部署指南

本文档提供从零开始部署 KMS（关键生产指标实时监测与动态预警系统）的详细步骤。

---

## 📋 目录

1. [系统要求](#系统要求)
2. [macOS 部署步骤](#macos-部署步骤)
3. [Windows 部署步骤](#windows-部署步骤)
4. [Linux 部署步骤](#linux-部署步骤)
5. [验证部署](#验证部署)
6. [常见问题](#常见问题)

---

## 系统要求

### 硬件要求
- CPU: 2核心及以上
- 内存: 4GB 及以上
- 磁盘: 10GB 可用空间

### 软件要求
- Python 3.9 或更高版本
- MySQL 5.7 或更高版本
- 浏览器: Chrome / Firefox / Safari / Edge（最新版本）

---

## macOS 部署步骤

### 第一步：安装 Homebrew（如果没有）

```bash
# 检查是否已安装
brew --version

# 如果没有安装，运行以下命令
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### 第二步：安装 Python 3

```bash
# 检查 Python 版本
python3 --version

# 如果版本低于 3.9 或未安装，使用 Homebrew 安装
brew install python@3.11

# 验证安装
python3 --version
```

### 第三步：安装 MySQL

```bash
# 使用 Homebrew 安装 MySQL
brew install mysql

# 启动 MySQL 服务
brew services start mysql

# 设置 root 密码（首次安装）
mysql_secure_installation
# 按提示操作：
# - 设置 root 密码
# - 移除匿名用户: Y
# - 禁止 root 远程登录: Y
# - 移除测试数据库: Y
# - 重新加载权限表: Y
```

### 第四步：创建数据库和用户

```bash
# 登录 MySQL
mysql -u root -p
# 输入刚才设置的 root 密码
```

在 MySQL 命令行中执行：

```sql
-- 创建数据库
CREATE DATABASE kms CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 创建用户
CREATE USER 'kms'@'localhost' IDENTIFIED BY '123456';

-- 授权
GRANT ALL PRIVILEGES ON kms.* TO 'kms'@'localhost';

-- 刷新权限
FLUSH PRIVILEGES;

-- 退出
EXIT;
```

### 第五步：获取项目代码

```bash
# 假设你已经有项目代码
cd /path/to/TeamAssignDemo

# 如果是从 Git 克隆
# git clone <你的仓库地址>
# cd TeamAssignDemo
```

### 第六步：创建 Python 虚拟环境（推荐）

```bash
# 在项目根目录
python3 -m venv .venv

# 激活虚拟环境
source .venv/bin/activate

# 你会看到命令行前面出现 (.venv)
```

### 第七步：安装 Python 依赖

```bash
# 确保在项目根目录，虚拟环境已激活
pip install --upgrade pip

# 安装项目依赖
pip install -r backend/requirements.txt

# 验证安装
pip list
```

### 第八步：配置环境变量

```bash
# 复制环境变量模板
cp ops/env.example .env

# 编辑 .env 文件
nano .env  # 或使用你喜欢的编辑器
```

修改 `.env` 文件内容：

```env
# 数据库配置
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=kms
DB_PASSWORD=123456      # 改成你设置的密码
DB_NAME=kms

# 采集器配置
COLLECTOR_INTERVAL=60
HOST_ID=localhost       # 或改成你的主机名

# 日志配置
LOG_LEVEL=INFO
LOG_DIR=logs

# API配置
API_HOST=0.0.0.0
API_PORT=8000

# 可选：管理口令（留空则不启用）
ADMIN_PASSWORD=
```

### 第九步：初始化数据库

```bash
# 执行建表脚本
mysql -h 127.0.0.1 -u kms -p123456 kms < ops/setup.sql

# 验证表是否创建成功
mysql -h 127.0.0.1 -u kms -p123456 -e "USE kms; SHOW TABLES;"

# 应该看到三个表：alerts, metadata, metrics
```

### 第十步：测试单个模块（可选但推荐）

```bash
# 测试后端 API（前台运行，按 Ctrl+C 停止）
python -m backend.app.main

# 在另一个终端测试
curl http://localhost:8000/health
# 应该返回: {"status":"healthy","database":"connected"}

# 停止后端（Ctrl+C）

# 测试采集器
python -m collector.collector
# 应该看到日志输出，等待60秒会看到第一次采集
# Ctrl+C 停止

# 测试分析器
python -m analyzer.analyzer
# 应该看到日志输出
# Ctrl+C 停止
```

### 第十一步：启动所有服务

```bash
# 确保在项目根目录
# 启动后端服务（API + 采集器 + 分析器）
bash ops/start.sh

# 查看日志确认启动成功
tail -f logs/collector.log
# 按 Ctrl+C 退出查看

# 启动前端服务
bash ops/start_frontend.sh
```

### 第十二步：访问系统

```bash
# 在浏览器打开
open http://localhost:8080        # 前端监控页面
open http://localhost:8000/docs   # API 文档

# 或直接输入地址
# 前端: http://localhost:8080
# API: http://localhost:8000/docs
```

### 第十三步：验证系统运行

```bash
# 检查所有进程
ps aux | grep -E "python -m (backend|collector|analyzer)" | grep -v grep

# 查看最新采集的数据
curl "http://localhost:8000/metrics?page=1&page_size=3" | python -m json.tool

# 查看系统配置
curl "http://localhost:8000/config" | python -m json.tool
```

---

## Windows 部署步骤

### 第一步：安装 Python

1. 访问 [Python 官网](https://www.python.org/downloads/windows/)
2. 下载 Python 3.11 或更高版本的安装包
3. 运行安装程序
4. **重要：勾选 "Add Python to PATH"**
5. 点击 "Install Now"

验证安装：

```batch
# 打开 CMD 或 PowerShell
python --version
# 应显示: Python 3.11.x
```

### 第二步：安装 MySQL

**方法一：使用 MySQL Installer（推荐）**

1. 访问 [MySQL 官网](https://dev.mysql.com/downloads/installer/)
2. 下载 MySQL Installer
3. 运行安装程序
4. 选择 "Developer Default" 或 "Server only"
5. 设置 root 密码（记住这个密码！）
6. 完成安装

**方法二：使用 XAMPP（简单）**

1. 下载 [XAMPP](https://www.apachefriends.org/)
2. 安装后启动 MySQL 服务
3. 默认没有 root 密码

验证安装：

```batch
# 打开 CMD
mysql --version

# 登录 MySQL
mysql -u root -p
# 输入密码（XAMPP 默认为空，直接回车）
```

### 第三步：创建数据库和用户

在 MySQL 命令行中执行：

```sql
-- 创建数据库
CREATE DATABASE kms CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 创建用户
CREATE USER 'kms'@'localhost' IDENTIFIED BY '123456';

-- 授权
GRANT ALL PRIVILEGES ON kms.* TO 'kms'@'localhost';

-- 刷新权限
FLUSH PRIVILEGES;

-- 退出
EXIT;
```

### 第四步：获取项目代码

```batch
REM 使用 Git 克隆（如果已安装 Git）
git clone <你的仓库地址>
cd TeamAssignDemo

REM 或直接解压项目压缩包到目录
cd C:\path\to\TeamAssignDemo
```

### 第五步：创建虚拟环境（推荐）

```batch
REM 在项目根目录
python -m venv .venv

REM 激活虚拟环境
.venv\Scripts\activate

REM 你会看到命令行前面出现 (.venv)
```

### 第六步：安装 Python 依赖

```batch
REM 确保虚拟环境已激活
python -m pip install --upgrade pip

REM 安装依赖
pip install -r backend\requirements.txt

REM 验证安装
pip list
```

### 第七步：配置环境变量

```batch
REM 复制环境变量模板
copy ops\env.example .env

REM 使用记事本编辑
notepad .env
```

修改 `.env` 文件内容（同 macOS 部分）

### 第八步：初始化数据库

**方法一：使用命令行**

```batch
mysql -h 127.0.0.1 -u kms -p123456 kms < ops\setup.sql
```

**方法二：使用 MySQL Workbench**

1. 打开 MySQL Workbench
2. 连接到本地数据库
3. 打开 `ops/setup.sql` 文件
4. 执行脚本

验证：

```batch
mysql -h 127.0.0.1 -u kms -p123456 -e "USE kms; SHOW TABLES;"
```

### 第九步：测试单个模块（可选）

```batch
REM 测试后端
python -m backend.app.main
REM 在浏览器访问 http://localhost:8000/docs
REM 按 Ctrl+C 停止

REM 测试采集器
python -m collector.collector
REM 查看日志输出，Ctrl+C 停止

REM 测试分析器
python -m analyzer.analyzer
REM 查看日志输出，Ctrl+C 停止
```

### 第十步：启动所有服务

```batch
REM 在项目根目录双击运行
ops\start.bat

REM 或在 CMD 中运行
cd C:\path\to\TeamAssignDemo
ops\start.bat
```

### 第十一步：启动前端

```batch
REM 双击运行
ops\start_frontend.bat

REM 或在 CMD 中运行
ops\start_frontend.bat
```

### 第十二步：访问系统

```batch
REM 在浏览器打开
start http://localhost:8080        # 前端
start http://localhost:8000/docs   # API 文档
```

### 第十三步：验证系统运行

```batch
REM 查看进程
tasklist | findstr python

REM 测试 API
curl http://localhost:8000/health

REM 查看数据
curl "http://localhost:8000/metrics?page=1&page_size=3"
```

---

## Linux 部署步骤

### 第一步：更新系统

```bash
# Ubuntu/Debian
sudo apt update && sudo apt upgrade -y

# CentOS/RHEL
sudo yum update -y
```

### 第二步：安装 Python 3

```bash
# Ubuntu/Debian
sudo apt install python3 python3-pip python3-venv -y

# CentOS/RHEL
sudo yum install python3 python3-pip -y

# 验证
python3 --version
```

### 第三步：安装 MySQL

**Ubuntu/Debian:**

```bash
sudo apt install mysql-server -y

# 启动服务
sudo systemctl start mysql
sudo systemctl enable mysql

# 安全配置
sudo mysql_secure_installation
```

**CentOS/RHEL:**

```bash
sudo yum install mysql-server -y

# 启动服务
sudo systemctl start mysqld
sudo systemctl enable mysqld

# 获取临时密码
sudo grep 'temporary password' /var/log/mysqld.log

# 安全配置
sudo mysql_secure_installation
```

### 第四步：创建数据库和用户

```bash
# 登录 MySQL
sudo mysql -u root -p
```

执行 SQL（同 macOS 部分）

### 第五步到第十三步

基本与 macOS 相同，使用 bash 命令。

主要区别：
- 使用 `sudo` 安装系统包
- 服务管理使用 `systemctl`
- 可能需要配置防火墙：

```bash
# 开放端口（如果需要外部访问）
sudo ufw allow 8000/tcp
sudo ufw allow 8080/tcp
```

---

## 验证部署

### 1. 检查服务状态

**macOS / Linux:**

```bash
# 查看进程
ps aux | grep python

# 检查端口
lsof -i:8000
lsof -i:8080

# 查看日志
tail -f logs/collector.log
tail -f logs/analyzer.log
tail -f logs/backend.out
```

**Windows:**

```batch
REM 查看进程
tasklist | findstr python

REM 检查端口
netstat -ano | findstr :8000
netstat -ano | findstr :8080

REM 查看日志
type logs\collector.log
type logs\analyzer.log
```

### 2. 测试 API 接口

```bash
# 健康检查
curl http://localhost:8000/health

# 查看配置
curl http://localhost:8000/config

# 查看最新指标
curl "http://localhost:8000/metrics?page=1&page_size=3"

# 查看告警（如果有）
curl "http://localhost:8000/alerts?page=1&page_size=10"
```

### 3. 测试前端页面

1. 打开浏览器访问 `http://localhost:8080`
2. 应该看到：
   - 实时监控卡片（CPU、内存、磁盘、网络）
   - 两个趋势图表
   - 告警列表
3. 等待 10 秒，数据应该自动刷新

### 4. 验证数据采集

```bash
# 等待 60 秒后查询数据库
mysql -h 127.0.0.1 -u kms -p123456 -e "USE kms; SELECT COUNT(*) FROM metrics;"

# 应该看到记录数在增加

# 查看最新的几条记录
mysql -h 127.0.0.1 -u kms -p123456 -e "USE kms; SELECT * FROM metrics ORDER BY timestamp DESC LIMIT 3;"
```

---

## 常见问题

### Q1: MySQL 连接失败

**错误信息:**
```
Can't connect to MySQL server on '127.0.0.1'
```

**解决方法:**

```bash
# 检查 MySQL 是否运行
# macOS
brew services list | grep mysql

# Linux
sudo systemctl status mysql

# Windows
net start | findstr MySQL

# 重启 MySQL
# macOS
brew services restart mysql

# Linux
sudo systemctl restart mysql

# Windows
net stop MySQL80
net start MySQL80
```

### Q2: 端口被占用

**错误信息:**
```
Address already in use
```

**解决方法:**

```bash
# macOS/Linux - 查找并杀掉进程
lsof -ti:8000 | xargs kill -9
lsof -ti:8080 | xargs kill -9

# Windows
for /f "tokens=5" %a in ('netstat -ano ^| findstr :8000') do taskkill /F /PID %a
for /f "tokens=5" %a in ('netstat -ano ^| findstr :8080') do taskkill /F /PID %a
```

### Q3: Python 模块未找到

**错误信息:**
```
ModuleNotFoundError: No module named 'xxx'
```

**解决方法:**

```bash
# 确保虚拟环境已激活
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows

# 重新安装依赖
pip install -r backend/requirements.txt
```

### Q4: 权限错误（Linux）

**错误信息:**
```
Permission denied
```

**解决方法:**

```bash
# 给脚本添加执行权限
chmod +x ops/start.sh
chmod +x ops/stop.sh
chmod +x ops/start_frontend.sh
chmod +x ops/stop_frontend.sh

# 或使用 sudo
sudo bash ops/start.sh
```

### Q5: 前端页面无数据

**可能原因:**
1. 后端未启动
2. 浏览器跨域问题
3. 采集器未采集到数据

**解决方法:**

```bash
# 1. 检查后端是否运行
curl http://localhost:8000/health

# 2. 确保使用 HTTP 服务器访问前端（不要直接双击 HTML）
bash ops/start_frontend.sh  # macOS/Linux
ops\start_frontend.bat      # Windows

# 3. 检查数据库是否有数据
curl "http://localhost:8000/metrics?page=1&page_size=1"
```

### Q6: 采集器报 SQL 错误

**错误信息:**
```
Textual SQL expression should be explicitly declared as text()
```

**解决方法:**

这个问题已经在代码中修复，确保你使用的是最新版本的代码。如果还有问题，检查 `collector/collector.py` 中的 SQL 语句是否都用 `text()` 包装。

### Q7: 数据库编码问题

**错误信息:**
```
Incorrect string value
```

**解决方法:**

```sql
-- 修改数据库编码
ALTER DATABASE kms CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 修改表编码
ALTER TABLE metrics CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
ALTER TABLE metadata CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
ALTER TABLE alerts CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

---

## 停止系统

### macOS / Linux

```bash
# 停止后端服务
bash ops/stop.sh

# 停止前端服务
bash ops/stop_frontend.sh
```

### Windows

```batch
REM 停止后端服务
ops\stop.bat

REM 停止前端服务
ops\stop_frontend.bat
```

---

## 开机自启动（可选）

### macOS - 使用 launchd

创建 plist 文件（不在本文档范围内，需要时可查阅 macOS launchd 文档）

### Linux - 使用 systemd

创建服务文件 `/etc/systemd/system/kms-backend.service`:

```ini
[Unit]
Description=KMS Backend Service
After=mysql.service

[Service]
Type=simple
User=your-username
WorkingDirectory=/path/to/TeamAssignDemo
ExecStart=/path/to/TeamAssignDemo/.venv/bin/python -m backend.app.main
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

启用服务：

```bash
sudo systemctl enable kms-backend
sudo systemctl start kms-backend
```

### Windows - 使用任务计划程序

1. 打开"任务计划程序"
2. 创建基本任务
3. 触发器：启动时
4. 操作：启动程序
5. 程序：`C:\path\to\TeamAssignDemo\ops\start.bat`

---

## 下一步

部署完成后，你可以：

1. 📖 阅读 [COMMANDS.md](COMMANDS.md) 了解所有命令
2. 🎨 自定义前端样式和图表
3. 📊 调整采集周期和告警阈值
4. 🔍 查看 API 文档：http://localhost:8000/docs
5. 📱 开发移动端界面（可选）

---

## 技术支持

遇到问题？

1. 查看日志文件：`logs/` 目录
2. 检查 [常见问题](#常见问题) 章节
3. 参考 [COMMANDS.md](COMMANDS.md) 命令手册

---

**部署完成！享受你的 KMS 监控系统吧！** 🎉
