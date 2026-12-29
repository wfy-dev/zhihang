@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

:: ========================================
::   Admin Frontend - Start Script
::   Port: 3000
:: ========================================

title Admin Frontend (3000)

echo.
echo ========================================
echo     Admin Frontend - Starting...
echo ========================================
echo.

set "PROJECT_ROOT=%~dp0.."
cd /d "%PROJECT_ROOT%\apps\web-admin\zhihagn-admin\zhihang-admin"

if not exist "node_modules" (
    echo [INFO] Installing dependencies...
    call npm install --registry=https://registry.npmmirror.com
    if errorlevel 1 (
        echo [ERROR] Installation failed!
        pause
        exit /b 1
    )
)

echo [OK] Starting Admin Frontend on port 3000...
echo [INFO] Access URL: http://localhost:3000
echo.

npm run dev -- --port 3000

pause
