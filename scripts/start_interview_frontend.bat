@echo off
chcp 65001 >nul

:: ========================================
::   面试官前端 启动脚本
::   端口: 3001
:: ========================================

title 面试官前端 (3001)

set "PROJECT_ROOT=%~dp0.."
cd /d "%PROJECT_ROOT%\apps\zhihang-agent-interview\interview-frontend"

echo.
echo ========================================
echo   面试官前端 启动中...
echo ========================================
echo.

:: 检查并安装依赖
if not exist "node_modules" (
    echo [提示] 正在安装依赖...
    call npm install
)

echo [启动] 面试官前端 运行在 http://localhost:3001
echo.
echo 按 Ctrl+C 停止服务
echo.

:: 启动服务
npm run dev
