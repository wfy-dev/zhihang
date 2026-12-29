@echo off
chcp 65001 >nul

:: ========================================
::   面试官后端 启动脚本
::   端口: 8000
:: ========================================

title 面试官后端服务 (8000)

set "PROJECT_ROOT=%~dp0.."
cd /d "%PROJECT_ROOT%\apps\zhihang-agent-interview\interview-backend"

echo.
echo ========================================
echo   面试官后端 启动中...
echo ========================================
echo.

:: 检查虚拟环境
if not exist "venv" (
    echo [提示] 正在创建Python虚拟环境...
    python -m venv venv
)

:: 激活虚拟环境并安装依赖
call venv\Scripts\activate.bat

:: 始终安装/更新依赖以确保完整性
echo [提示] 正在检查并安装依赖...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --quiet
pip install PyJWT -i https://pypi.tuna.tsinghua.edu.cn/simple --quiet

:: 设置环境变量（SSO密钥需与主项目一致）
set AUTH_TOKEN_SECRET=zhihang-dev-secret-change-me

echo [启动] 面试官后端 运行在 http://localhost:8000
echo [文档] Swagger UI: http://localhost:8000/docs
echo.
echo 按 Ctrl+C 停止服务
echo.

:: 启动服务
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
