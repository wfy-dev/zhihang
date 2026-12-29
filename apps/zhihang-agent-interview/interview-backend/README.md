# 职航 AI 面试官后端系统

基于 FastAPI + PostgreSQL + WebSocket 的 AI 面试系统后端服务。

## 📁 项目结构

```
interview-backend/
├── app/
│   ├── __init__.py           # Python 包标识
│   ├── main.py               # 应用入口，挂载路由
│   │
│   ├── api/                  # HTTP API 接口层
│   │   ├── __init__.py
│   │   ├── endpoints.py      # RESTful 端点
│   │   ── websockets.py     # WebSocket 处理
│   │
│   ├── core/                 # 核心配置与工具
│   │   ├── __init__.py
│   │   ├── config.py         # 环境配置管理
│   │   └── ws_manager.py     # WebSocket 连接管理器
│   │
│   ├── routers/              # 路由层（API 入口）
│   │   ├── __init__.py
│   │   ├── auth.py           # 登录/注册路由
│   │   └── interview_ws.py   # 面试 WebSocket 路由
│   │
│   ├── services/             # 业务逻辑层（核心）
│   │   ├── __init__.py
│   │   ├── llm_service.py    # 大模型调用 (DashScope/OpenAI)
│   │   ├── tts_service.py    # 文字转语音服务
│   │   ├── asr_service.py    # 语音识别服务
│   │   ── avatar_service.py # 数字人形象服务
│   │
│   └── utils/                # 工具函数
│       ├── __init__.py
│       └── prompt_manager.py # Prompt 模板管理
│
├── venv/                     # Python 虚拟环境
├── requirements.txt          # 依赖包列表
└── .vscode/                  # VSCode 配置
    └── settings.json         # IDE 解释器配置
```

## 🚀 快速开始

### 1. 环境要求

- Python 3.11+
- PostgreSQL 14+
- Windows / Linux / macOS

### 2. 安装依赖

```bash
# 进入项目目录
cd interview-backend

# 激活虚拟环境（如果已存在）
.\venv\Scripts\activate

# 或者重新创建虚拟环境
python -m venv venv
.\venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置环境变量

在项目根目录创建 `.env` 文件：

```env
# 数据库配置
DB_HOST=localhost
DB_PORT=5432
DB_NAME=zhihang
DB_USER=postgres
DB_PASSWORD=your_password

# AI 服务配置
DASHSCOPE_API_KEY=your_dashscope_api_key
OPENAI_API_KEY=your_openai_api_key
```

### 4. 启动服务

#### 方式一：直接运行（推荐）

```bash
cd interview-backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 方式二：使用 PowerShell 脚本

```powershell
cd "D:\课程\2025_2026\私有云\zhihang-agent-interview\interview-backend"
$env:PYTHONPATH="D:\课程\2025_2026\私有云\zhihang-agent-interview\interview-backend"
.\venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 方式三：在 VSCode 中运行

1. 打开 `app/main.py`
2. 按 `F5` 或点击调试按钮
3. 选择 "Python: FastAPI" 配置

### 5. 验证服务

访问以下地址验证服务是否正常运行：

- **API 文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/api/auth/login (POST)

## 🔌 API 接口

### 认证接口

#### 用户登录

```http
POST /api/auth/login
Content-Type: application/json

{
  "username": "test_user",
  "password": "test_password"
}
```

**响应示例：**

```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "userId": 1,
    "username": "test_user",
    "roleType": "candidate",
    "token": "mock_token_for_user_1"
  }
}
```

#### 用户注册

```http
POST /api/auth/register
Content-Type: application/json

{
  "username": "new_user",
  "password": "new_password"
}
```

### WebSocket 接口

#### 面试会话

```javascript
// 建立 WebSocket 连接
const ws = new WebSocket('ws://localhost:8000/ws/interview?sessionId=10314&avatarId=interviewer.vrm');

// 发送消息
ws.send(JSON.stringify({
  text: "我熟悉 Java 和 Spring Boot 框架"
}));

// 接收回复
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('AI 回复:', data.content);
  console.log('音频数据:', data.audio); // Base64 编码的音频
};
```

**支持的 Avatar ID：**

| Avatar ID | 人设类型 | 声音类型 |
|-----------|----------|----------|
| `interviewer.vrm` | 火爆架构师 | zhiqiang |
| `interviewer1.vrm` | 温和 HRBP | zhimi |
| 其他 | 冷酷项目经理 | zhifei |

## ️ 技术栈

### 后端

- **Web 框架**: FastAPI 0.115.0
- **异步服务器**: Uvicorn 0.31.0
- **数据库**: PostgreSQL (psycopg2-binary 2.9.9)
- **ORM**: SQLAlchemy 2.0.50
- **AI 服务**:
  - OpenAI SDK 2.41.1
  - DashScope (通义千问) 1.25.21
- **TTS**: edge-tts 7.2.8
- **WebSocket**: websockets 16.0
- **配置管理**: python-dotenv 1.2.2

### 前端（独立项目）

- **框架**: Vue 3 + Vite
- **状态管理**: Pinia
- **3D 渲染**: Three.js + @pixiv/three-vrm
- **通信**: WebSocket API

##  依赖说明

主要依赖包见 `requirements.txt`：

```txt
fastapi==0.115.0
uvicorn==0.31.0
websockets==16.0
openai==2.41.1
dashscope==1.25.21
edge-tts==7.2.8
psycopg2-binary==2.9.9
SQLAlchemy==2.0.50
python-dotenv==1.2.2
pydantic==2.9.2
```

## ️ 配置说明

### 数据库表结构

需要创建以下表：

```sql
-- 用户表
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role_type VARCHAR(20) DEFAULT 'candidate',
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 面试会话表
CREATE TABLE interview_sessions (
    session_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id),
    job_requirements TEXT,
    resume_summary TEXT,
    interviewer_persona TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 面试记录表
CREATE TABLE interview_records (
    record_id SERIAL PRIMARY KEY,
    session_id INT REFERENCES interview_sessions(session_id),
    question TEXT,
    answer TEXT,
    score INT CHECK (score BETWEEN 1 AND 5),
    star_analysis TEXT,
    feedback TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `DB_HOST` | 数据库主机 | localhost |
| `DB_PORT` | 数据库端口 | 5432 |
| `DB_NAME` | 数据库名称 | zhihang |
| `DB_USER` | 数据库用户 | postgres |
| `DB_PASSWORD` | 数据库密码 | 无 |
| `DASHSCOPE_API_KEY` | 通义千问 API Key | 无 |

##  常见问题

### 1. ModuleNotFoundError: No module named 'xxx'

**原因**: Python 找不到项目模块

**解决方案**:

```bash
# 设置 PYTHONPATH 环境变量
$env:PYTHONPATH="项目根目录路径"

# 或使用虚拟环境中的 Python
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

### 2. WebSocket 连接断开

**原因**: 心跳超时或网络问题

**解决方案**:

- 检查前端 `useChatSocket.ts` 中的重连逻辑
- 确保后端 `ws_manager.py` 正确处理异常
- 添加心跳包机制（每 30 秒发送一次 ping）

### 3. CORS 错误

**原因**: 跨域请求被阻止

**解决方案**: 已在 `main.py` 中配置 CORS 中间件，允许所有来源。如需限制，修改 `allow_origins` 参数。

### 4. 中文路径导致的问题

**原因**: Windows 路径包含中文字符

**解决方案**:

- 使用绝对路径启动服务
- 设置 `PYTHONPATH` 环境变量
- 建议使用英文路径部署项目

## 📝 开发规范

### 代码风格

- 遵循 PEP 8 规范
- 使用类型注解（Type Hints）
- 函数和类添加 docstring

### 提交规范

```
feat: 添加新功能
fix: 修复 bug
docs: 更新文档
style: 代码格式调整
refactor: 重构代码
test: 添加测试
chore: 构建过程或辅助工具的变动
```

## 🤝 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目仅供学习和内部使用，未经授权不得用于商业用途。

## 📞 联系方式

如有问题，请联系开发团队或提交 Issue。

---

**最后更新**: 2026-06-15
