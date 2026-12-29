@echo off
chcp 65001 >nul

:: ========================================
::   职航项目 - 服务状态检查脚本
::   检查所有服务是否正在运行
:: ========================================

title 职航项目 - 服务状态检查

setlocal enabledelayedexpansion

echo.
echo ========================================
echo       职航项目 - 服务状态检查
echo ========================================
echo.

:: 定义要检查的端口
set "PORTS=8080:API Gateway,8000:面试官后端,5173:求职者端前端,5175:HR端前端,3001:面试官前端,8081:Admin管理后台"

echo 正在检查服务状态...
echo.

set RUNNING=0
set STOPPED=0

for %%p in (%PORTS%) do (
    for /f "tokens=1,2 delims=:" %%a in ("%%p") do (
        set PORT=%%a
        set NAME=%%b
        
        netstat -ano | findstr :%%a | findstr LISTENING >nul 2>&1
        if errorlevel 1 (
            echo   [STOPPED] !NAME! (端口 %%a)
            set /a STOPPED+=1
        ) else (
            echo   [RUNNING] !NAME! (端口 %%a)
            set /a RUNNING+=1
        )
    )
)

echo.
echo ========================================
echo   状态汇总
echo ========================================
echo.
echo   运行中: %RUNNING% 个服务
echo   已停止: %STOPPED% 个服务
echo.

if %RUNNING% GTR 0 (
    echo   提示: 运行 scripts\stop_all.bat 可停止所有服务
)

if %STOPPED% GTR 0 (
    echo   提示: 运行 scripts\start_all.bat 可启动所有服务
)

echo.
echo ========================================
echo.

pause
