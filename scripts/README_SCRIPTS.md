# 职航项目 - 跨平台启动脚本使用说明

##  脚本目录

所有启动脚本位于项目根目录的 `scripts` 文件夹中：

### Windows (批处理)
```
scripts/
├── start_all.bat              # 一键启动所有服务
├── stop_all.bat               # 一键停止所有服务
├── check_status.bat           # 检查所有服务状态
│
├── start_api_gateway.bat      # 单独启动 API Gateway
├── start_interview_backend.bat # 单独启动面试官后端
├── start_jobseeker_frontend.bat # 单独启动求职者端前端
── start_hr_frontend.bat      # 单独启动HR端前端
├── start_interview_frontend.bat # 单独启动面试官前端
└── start_admin_backend.bat    # 单独启动Admin管理后台
```

### macOS (Shell)
```
scripts/
├── start_all_macos.sh         # 一键启动所有服务
└── stop_all_macos.sh          # 一键停止所有服务
```

### Linux (Shell)
```
scripts/
├── start_all_linux.sh         # 一键启动所有服务
└── stop_all_linux.sh          # 一键停止所有服务
```

---

## 🚀 快速开始

### Windows

**方式一：一键启动所有服务（推荐）**

双击运行 `scripts\start_all.bat`

该脚本会：
1. 自动检查并创建Python虚拟环境
2. 自动安装所有Python和Node.js依赖
3. 依次启动7个服务（3个后端 + 4个前端）
4. 显示所有服务的访问地址

**方式二：单独启动各个服务**

根据需要运行对应的脚本（见上方列表）

### macOS

```bash
# 首次使用需要添加执行权限
chmod +x scripts/*.sh

# 启动所有服务
./scripts/start_all_macos.sh

# 停止所有服务
./scripts/stop_all_macos.sh
```

### Linux

```bash
# 首次使用需要添加执行权限
chmod +x scripts/*.sh

# 启动所有服务
./scripts/start_all_linux.sh

# 停止所有服务
./scripts/stop_all_linux.sh
```

---

##  服务说明

| 服务名称 | 端口 | 技术栈 | 说明 |
|---------|------|--------|------|
| API Gateway | 8080 | Python FastAPI | 主后端服务，提供核心API |
| 面试官后端 | 8000 | Python FastAPI | 面试系统后端，支持SSO |
| Admin后端 | 8001 | Python FastAPI | 管理员后台系统 |
| 求职者端前端 | 5174 | Vue 3 + Vite | 求职者使用的前端应用 |
| HR端前端 | 5173 | Vue 3 + Vite | HR使用的前端应用 |
| 面试官前端 | 3001 | Vue 3 + Vite | 面试系统前端界面 |
| 管理端前端 | 3000 | Vue 3 + Vite | 管理员前端界面 |

---

##  功能特性

### 自动环境检测
- ✅ 自动检测Python虚拟环境是否存在
- ✅ 自动创建虚拟环境（如不存在）
- ✅ 自动安装Python依赖
- ✅ 自动安装Node.js依赖（npm install）

### 智能启动
- ✅ 检查端口是否已被占用
- ✅ 避免重复启动
- ✅ 后台运行服务（macOS/Linux）
- ✅ 记录PID文件便于管理

### 日志管理
- ✅ 后端日志：`apps/*/server.log`
- ✅ 前端日志：`apps/*/frontend.log`
- ✅ PID文件：`apps/*/server.pid`、`apps/*/frontend.pid`

### 优雅关闭
- ✅ 根据端口查找并停止进程
- ✅ 清理PID文件
- ✅ 验证服务是否完全停止

---

## 📝 查看日志

### macOS/Linux
```bash
# 实时查看后端日志
tail -f apps/zhihang-agent-interview/interview-backend/server.log

# 实时查看前端日志
tail -f apps/web-jobseeker/frontend.log

# 查看所有日志
tail -f apps/*/server.log apps/*/frontend.log
```

### Windows
```cmd
# 使用PowerShell查看日志
Get-Content -Path "apps\zhihang-agent-interview\interview-backend\server.log" -Wait

# 或使用记事本打开
notepad apps\web-jobseeker\frontend.log
```

---

## ⚠️ 注意事项

### 1. 首次使用
- **Windows**: 直接运行即可
- **macOS/Linux**: 需要先添加执行权限 `chmod +x scripts/*.sh`

### 2. 依赖安装
- 确保已安装 Python 3.8+
- 确保已安装 Node.js 16+
- 确保已安装 npm 或 yarn

### 3. 端口冲突
如果某个端口已被占用，脚本会跳过该服务的启动。请先停止占用端口的进程：

```bash
# macOS/Linux
lsof -i :<端口号>
kill -9 <PID>

# Windows
netstat -ano | findstr :<端口号>
taskkill /F /PID <PID>
```

### 4. 防火墙
确保以下端口未被防火墙阻止：
- 8080, 8000, 8001 (后端)
- 5174, 5173, 3001, 3000 (前端)

---

## 🐛 故障排查

### 问题1: 服务启动失败
**解决方案：**
1. 查看对应服务的日志文件
2. 检查端口是否被占用
3. 确认依赖是否正确安装
4. 尝试单独启动该服务

### 问题2: 虚拟环境激活失败
**解决方案：**
```bash
# macOS/Linux - 手动创建虚拟环境
cd apps/zhihang-agent-interview/interview-backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Windows - 手动创建虚拟环境
cd apps\zhihang-agent-interview\interview-backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 问题3: 前端依赖安装失败
**解决方案：**
```bash
# 清除npm缓存
npm cache clean --force

# 删除node_modules重新安装
rm -rf node_modules package-lock.json
npm install
```

---

## 📞 技术支持

如遇问题，请：
1. 查看相关日志文件
2. 检查系统环境是否符合要求
3. 联系开发团队或提交Issue

---

最后更新: 2026年6月19日  
维护者: 职航开发团队
