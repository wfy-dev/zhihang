@echo off
chcp 65001 >nul

:: ========================================
::   API Gateway 快速启动脚本（调试版）
::   端口: 8080
:: ========================================

title API Gateway - 快速启动 (8080)

set "PROJECT_ROOT=%~dp0.."
cd /d "%PROJECT_ROOT%\apps\api-gateway"

echo.
echo ========================================
echo   API Gateway 快速启动
echo ========================================
echo.

:: 检查虚拟环境
if not exist "venv" (
    echo [步骤 1/3] 正在创建Python虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo [错误] Python虚拟环境创建失败！请检查Python是否正确安装。
        pause
        exit /b 1
    )
) else (
    echo [步骤 1/3] 检测到现有虚拟环境
)

:: 激活虚拟环境并安装依赖
echo [步骤 2/3] 正在安装依赖包...
call venv\Scripts\activate.bat
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
    echo [错误] 依赖安装失败！
    pause
    exit /b 1
)

:: 设置环境变量
set AUTH_TOKEN_SECRET=zhihang-dev-secret-change-me

echo.
echo [步骤 3/3] 启动服务...
echo.
echo ========================================
echo   API Gateway 启动成功！
echo   访问地址: http://127.0.0.1:8080
echo   API文档:  http://127.0.0.1:8080/docs
echo ========================================
echo.
echo 提示: 按 Ctrl+C 可以停止服务
echo.

:: 启动服务
uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload
