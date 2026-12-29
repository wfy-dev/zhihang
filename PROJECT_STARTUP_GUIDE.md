# 职航项目启动指南

## 前置条件

### 1. 环境要求
- **Python**: 3.10+ (用于后端服务)
- **Node.js**: 18+ (用于前端服务)
- **PostgreSQL**: 14+ (数据库)
- **包管理器**: 
  - Python: pip 或 uv
  - Node.js: npm 或 pnpm

### 2. 数据库配置
确保 PostgreSQL 已启动并创建数据库：
```sql
CREATE DATABASE zhihang;
```

数据库连接信息（默认配置）：
- Host: localhost
- Port: 5432
- Database: zhihang
- User: postgres
- Password: 123456

---

## 启动步骤

### 第一步：初始化数据库（如果尚未执行）

```bash
# 进入项目根目录
cd d:/课程/2025_2026/私有云/zhihang

# 执行数据库初始化脚本
psql -U postgres -d zhihang -f scripts/db/postgresql/public.sql
```

> 注意：`public.sql` 是完整的数据库初始化脚本，包含所有表结构和初始数据

---

### 第二步：启动主项目后端 (api-gateway)

```bash
# 进入 api-gateway 目录
cd apps/api-gateway

# 创建虚拟环境（首次运行）
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 检查 .env 文件配置（应包含以下内容）
# APP_ENV=development
# API_HOST=127.0.0.1
# API_PORT=8080
# DB_HOST=127.0.0.1
# DB_PORT=5432
# DB_NAME=zhihang
# DB_USER=postgres
# DB_PASSWORD=123456
# AUTH_TOKEN_SECRET=zhihang-dev-secret-change-me
# AUTH_TOKEN_EXPIRES_SECONDS=604800

# 启动后端服务
uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload
```

**验证**: 访问 http://127.0.0.1:8080/docs 查看 Swagger UI

---

### 第三步：启动面试官后端服务

```bash
# 进入面试官后端目录
cd apps/zhihang-agent-interview/interview-backend

# 创建虚拟环境（首次运行）
python -m venv venv
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 需要额外安装 pyjwt 用于 SSO 认证
pip install PyJWT

# 检查 .env 文件配置
# ALIYUN_ACCESS_KEY_ID="your_access_key_id_here"
# ALIYUN_ACCESS_KEY_SECRET="your_access_key_secret_here"
# ALIYUN_AVATAR_APP_ID="your_avatar_app_id_here"
# DASHSCOPE_API_KEY="your_dashscope_api_key_here"

# 设置环境变量（SSO 密钥需与主项目一致）
set AUTH_TOKEN_SECRET=zhihang-dev-secret-change-me

# 启动后端服务
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**验证**: 访问 http://localhost:8000/docs 查看 Swagger UI

---

### 第四步：启动各前端服务

#### 4.1 启动求职者端前端 (web-jobseeker)

```bash
# 进入求职者端目录
cd apps/web-jobseeker

# 安装依赖（首次运行）
npm install

# 创建 .env 文件（如果不存在）
# VITE_API_BASE_URL=http://127.0.0.1:8080/api

# 启动开发服务器
npm run dev
```

**访问地址**: http://localhost:5173 或 http://localhost:5174

---

#### 4.2 启动面试官前端 (interview-frontend)

```bash
# 进入面试官前端目录
cd apps/zhihang-agent-interview/interview-frontend

# 安装依赖（首次运行）
npm install

# 检查 vite.config.ts 配置
# 确保代理配置指向正确的后端端口 (8000)

# 启动开发服务器
npm run dev
```

**访问地址**: http://localhost:3001

---

#### 4.3 启动管理后台前端 (web-admin) - 可选

```bash
# 进入管理后台目录
cd apps/web-admin

# 根据具体项目结构启动
# 如果是 Vue 项目：
npm install
npm run dev

# 如果是 Java Spring Boot 项目，使用 Maven/Gradle 启动
```

**访问地址**: 通常为 http://localhost:3000

---

## 服务端口总览

| 服务 | 端口 | 说明 |
|------|------|------|
| api-gateway (主后端) | 8080 | FastAPI 后端服务 |
| interview-backend (面试官后端) | 8000 | FastAPI 面试服务 |
| web-jobseeker (求职者端) | 5173/5174 | Vue 3 前端 |
| interview-frontend (面试官前端) | 3001 | Vue 3 面试界面 |
| web-admin (管理后台) | 3000 | 管理后台 |

---

## SSO 集成测试流程

### 1. 在求职者端注册/登录
- 访问 http://localhost:5173
- 注册新账号或使用已有账号登录
- 登录成功后会获得 JWT 令牌

### 2. 测试悬浮按钮
- 登录后，在页面右侧应该能看到悬浮的 AI 面试按钮
- 鼠标悬停时按钮会展开显示"开启 AI 模拟面试"文字
- 点击按钮会在新窗口打开面试系统

### 3. 验证 SSO 跳转
- 点击悬浮按钮后，应该自动跳转到 http://localhost:3001/sso?token=xxx
- 面试系统会自动验证令牌并登录
- 验证成功后跳转到面试房间页面

### 4. 检查用户同步
- 在面试官后端的数据库中查询 users 表
- 应该能看到从主系统同步过来的用户记录

---

## 常见问题排查

### 问题1: 端口被占用
```bash
# Windows 查看占用端口的进程
netstat -ano | findstr :8080
taskkill /PID <PID> /F

# Linux/Mac
lsof -i :8080
kill -9 <PID>
```

### 问题2: 数据库连接失败
- 检查 PostgreSQL 服务是否启动
- 确认数据库用户名密码正确
- 确认数据库 zhihang 已创建

### 问题3: SSO 认证失败 "无效的令牌"
- 确认两个后端服务使用相同的 `AUTH_TOKEN_SECRET`
- 检查求职者端发送的 token 是否正确
- 查看浏览器控制台和后端日志获取详细错误

### 问题4: 前端跨域问题
- 确认后端 CORS 配置正确
- api-gateway 的 CORS 应允许所有来源
- interview-backend 的 CORS 也应正确配置

### 问题5: Python 依赖安装失败
```bash
# 升级 pip
python -m pip install --upgrade pip

# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

---

## 快速启动脚本 (Windows)

创建 `start_all.bat` 在项目根目录：

```batch
@echo off
echo ========================================
echo   职航项目一键启动
echo ========================================

REM 启动主后端
start "API Gateway" cmd /k "cd apps\api-gateway && venv\Scripts\activate && uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload"

timeout /t 3

REM 启动面试官后端
start "Interview Backend" cmd /k "cd apps\zhihang-agent-interview\interview-backend && venv\Scripts\activate && set AUTH_TOKEN_SECRET=zhihang-dev-secret-change-me && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

timeout /t 3

REM 启动求职者端前端
start "Jobseeker Frontend" cmd /k "cd apps\web-jobseeker && npm run dev"

timeout /t 2

REM 启动面试官前端
start "Interview Frontend" cmd /k "cd apps\zhihang-agent-interview\interview-frontend && npm run dev"

echo.
echo ========================================
echo   所有服务已启动！
echo ========================================
echo   API Gateway:        http://127.0.0.1:8080
echo   Interview Backend:  http://localhost:8000
echo   Jobseeker Frontend: http://localhost:5173
echo   Interview Frontend: http://localhost:3001
echo ========================================
pause
```

---

## 开发建议

1. **日志监控**: 保持所有服务的终端窗口可见，便于查看日志
2. **数据库工具**: 推荐使用 pgAdmin 或 DBeaver 管理 PostgreSQL
3. **API 测试**: 使用 Postman 或直接访问 Swagger UI 测试接口
4. **热重载**: 所有服务都开启了热重载，修改代码后会自动重启

---

最后更新时间: 2026-06-18
