@echo off
chcp 65001 >nul

:: ========================================
::   Fix All Dependencies Issues
:: ========================================

title Fix All Dependencies

echo.
echo ========================================
echo   Fix All Dependencies
echo ========================================
echo.
echo This script will:
echo   [1] Install missing Python packages (including langchain, lightgbm)
echo   [2] Reinstall Node.js dependencies for all frontends
echo.
echo Press any key to start...
pause >nul

set "PROJECT_ROOT=%~dp0.."
cd /d "%PROJECT_ROOT%"

echo.
echo ========================================
echo   Step 1: Fix API Gateway
echo ========================================
echo.

cd apps\api-gateway
if exist "venv" (
    call venv\Scripts\activate.bat
    echo [INFO] Installing missing Python packages...
    
    echo [1/3] Installing lightgbm...
    pip install lightgbm^>=4.0.0 --timeout 300 --retries 10 --no-cache-dir -i https://mirrors.aliyun.com/pypi/simple/
    
    echo [2/3] Installing langchain...
    pip install langchain langgraph --timeout 120 --no-cache-dir -i https://mirrors.aliyun.com/pypi/simple/
    
    echo [3/3] Verifying all requirements...
    pip install -r requirements.txt --timeout 120 --no-cache-dir -i https://mirrors.aliyun.com/pypi/simple/
    
    if errorlevel 1 (
        echo [WARN] Some packages failed, retrying with Douban mirror...
        pip install -r requirements.txt --timeout 120 --no-cache-dir -i https://pypi.douban.com/simple/
    )
    
    echo [OK] API Gateway dependencies fixed!
) else (
    echo [ERROR] Virtual environment not found! Run preinstall_deps.bat first.
)

cd ..\..

echo.
echo ========================================
echo   Step 2: Fix Interview Backend
echo ========================================
echo.

cd apps\zhihang-agent-interview\interview-backend
if exist "venv" (
    call venv\Scripts\activate.bat
    echo [INFO] Verifying dependencies...
    pip install -r requirements.txt --timeout 120 -i https://mirrors.aliyun.com/pypi/simple/
    pip install PyJWT --timeout 120 -i https://mirrors.aliyun.com/pypi/simple/
    echo [OK] Interview Backend dependencies verified!
) else (
    echo [ERROR] Virtual environment not found!
)

cd ..\..\..

echo.
echo ========================================
echo   Step 3: Fix Frontend Dependencies
echo ========================================
echo.

:: Jobseeker
echo [1/3] Fixing Jobseeker Frontend...
cd apps\web-jobseeker
if exist "node_modules" (
    echo [INFO] Removing old node_modules...
    rmdir /s /q node_modules
)
echo [INFO] Reinstalling dependencies...
call npm install --registry=https://registry.npmmirror.com
echo [OK] Jobseeker Frontend fixed!

:: HR
echo.
echo [2/3] Fixing HR Frontend...
cd ..\web-hr
if exist "node_modules" (
    echo [INFO] Removing old node_modules...
    rmdir /s /q node_modules
)
echo [INFO] Reinstalling dependencies...
call npm install --registry=https://registry.npmmirror.com
echo [OK] HR Frontend fixed!

:: Interview Frontend
echo.
echo [3/3] Fixing Interview Frontend...
cd ..\zhihang-agent-interview\interview-frontend
if exist "node_modules" (
    echo [INFO] Removing old node_modules...
    rmdir /s /q node_modules
)
echo [INFO] Reinstalling dependencies...
call npm install --registry=https://registry.npmmirror.com
echo [OK] Interview Frontend fixed!

cd ..\..\..

echo.
echo ========================================
echo     All Dependencies Fixed!
echo ========================================
echo.
echo You can now start services:
echo   scripts\start_all_fixed.bat
echo.
echo Or individually:
echo   scripts\start_api_gateway_quick.bat
echo   scripts\start_interview_backend.bat
echo   scripts\start_jobseeker_frontend.bat
echo   scripts\start_hr_frontend.bat
echo   scripts\start_interview_frontend.bat
echo.
pause
