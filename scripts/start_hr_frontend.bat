@echo off
chcp 65001 >nul

:: ========================================
::   HR端前端 启动脚本
::   端口: 5175
:: ========================================

title HR端前端 (5175)

set "PROJECT_ROOT=%~dp0.."
cd /d "%PROJECT_ROOT%\apps\web-hr"

echo.
echo ========================================
echo   HR端前端 启动中...
echo ========================================
echo.

:: 检查并安装依赖
if not exist "node_modules" (
    echo [提示] 正在安装依赖...
    call npm install
)

echo [启动] HR端前端 运行在 http://localhost:5175
echo.
echo 按 Ctrl+C 停止服务
echo.

:: 启动服务（指定端口）
npm run dev -- --port 5175
