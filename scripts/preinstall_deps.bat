@echo off
chcp 65001 >nul

:: ========================================
::   Pre-install All Dependencies
::   Use this if start_all fails due to network issues
:: ========================================

title Pre-install Dependencies

echo.
echo ========================================
echo   Pre-install All Dependencies
echo ========================================
echo.
echo This script will install all Python and Node.js dependencies
echo using stable mirrors with extended timeout.
echo.
echo Press any key to start...
pause >nul

set "PROJECT_ROOT=%~dp0.."
cd /d "%PROJECT_ROOT%"

:: Set global mirror settings
set PIP_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/
set PIP_TIMEOUT=120

echo.
echo ========================================
echo   1/5: API Gateway Dependencies
echo ========================================
echo.

cd apps\api-gateway
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)
call venv\Scripts\activate.bat
echo [OK] Virtual environment activated!
echo [INFO] Python path: %VIRTUAL_ENV%
echo Installing dependencies (this may take 5-10 minutes)...
python -m pip install --upgrade pip
pip install -r requirements.txt --timeout 120 --trusted-host mirrors.aliyun.com -i http://mirrors.aliyun.com/pypi/simple/
if errorlevel 1 (
    echo Retry with official PyPI...
    pip install -r requirements.txt --timeout 120 --trusted-host pypi.org -i http://pypi.org/simple/
)
cd ..\..

echo.
echo ========================================
echo   2/5: Interview Backend Dependencies
echo ========================================
echo.

cd apps\zhihang-agent-interview\interview-backend
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)
call venv\Scripts\activate.bat
echo Installing dependencies (this may take 5-10 minutes)...
python -m pip install --upgrade pip -q
pip install -r requirements.txt --timeout 120 -i https://mirrors.aliyun.com/pypi/simple/
pip install PyJWT --timeout 120 -i https://mirrors.aliyun.com/pypi/simple/
if errorlevel 1 (
    echo Retry with official PyPI...
    pip install -r requirements.txt --timeout 120 -i https://pypi.org/simple/
    pip install PyJWT --timeout 120 -i https://pypi.org/simple/
)
cd ..\..\..

echo.
echo ========================================
echo   3/5: Jobseeker Frontend Dependencies
echo ========================================
echo.

cd apps\web-jobseeker
if not exist "node_modules" (
    echo Installing dependencies...
    call npm install --registry=https://registry.npmmirror.com
) else (
    echo Dependencies already installed
)
cd ..\..

echo.
echo ========================================
echo   4/5: HR Frontend Dependencies
echo ========================================
echo.

cd apps\web-hr
if not exist "node_modules" (
    echo Installing dependencies...
    call npm install --registry=https://registry.npmmirror.com
) else (
    echo Dependencies already installed
)
cd ..\..

echo.
echo ========================================
echo   5/5: Interview Frontend Dependencies
echo ========================================
echo.

cd apps\zhihang-agent-interview\interview-frontend
if not exist "node_modules" (
    echo Installing dependencies...
    call npm install --registry=https://registry.npmmirror.com
) else (
    echo Dependencies already installed
)
cd ..\..\..

echo.
echo ========================================
echo     All Dependencies Installed!
echo ========================================
echo.
echo You can now run:
echo   scripts\start_all_fixed.bat
echo.
echo Or start services individually using the start_*.bat scripts
echo.
pause
