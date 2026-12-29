@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

:: ========================================
::   Zhihang Project - Start All Services
::   Using Aliyun mirror for stability
:: ========================================

title Zhihang Project - Start All Services

echo.
echo ========================================
echo     Zhihang Project - Start Services
echo ========================================
echo.
echo Services to start:
echo   [0] MinIO Object Storage     - Port 9000
echo   [1] API Gateway              - Port 8080
echo   [2] Interview Backend        - Port 8001
echo   [3] Jobseeker Frontend       - Port 5174
echo   [4] HR Frontend              - Port 5175
echo   [5] Interview Frontend       - Port 3001
echo   [6] Admin Backend            - Port 8090 (Java)
echo   [7] Admin Frontend           - Port 3000
echo.
echo Mirror: Aliyun (faster in China)
echo Timeout: 120 seconds per package
echo.
echo Press any key to start... (Ctrl+C to cancel)
pause >nul

set "PROJECT_ROOT=%~dp0.."
cd /d "%PROJECT_ROOT%"

:: Set pip mirror globally
set PIP_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/
set PIP_TIMEOUT=120

echo.
echo ========================================
echo   Step 0: MinIO Object Storage
echo ========================================
echo.
echo [INFO] Starting MinIO server...
start "MinIO Server" cmd /c "D:\MinIO\bin\minio.exe server D:\MinIO\data --console-address :9001"
echo [SUCCESS] MinIO server started in background.

echo.
echo ========================================
echo   Step 1/7: API Gateway
echo ========================================
echo.

if not exist "apps\api-gateway\venv" (
    echo [INFO] Creating Python virtual environment...
    cd apps\api-gateway
    python -m venv venv
    cd ..\..
)

echo [INFO] Installing API Gateway dependencies...
echo [INFO] This may take several minutes, please wait...
cd apps\api-gateway
call venv\Scripts\activate.bat
python -m pip install --upgrade pip -q --timeout 120
pip install -r requirements.txt --timeout 120 -i https://mirrors.aliyun.com/pypi/simple/
if errorlevel 1 (
    echo [WARN] First attempt failed, retrying with official PyPI...
    pip install -r requirements.txt --timeout 120 -i https://pypi.org/simple/
)
if errorlevel 1 (
    echo [ERROR] Installation failed! Please check your network connection.
    pause
    exit /b 1
)
cd ..\..

echo [OK] Starting API Gateway...
start "API Gateway (8080)" cmd /k "cd /d %PROJECT_ROOT%\apps\api-gateway && call venv\Scripts\activate.bat && set AUTH_TOKEN_SECRET=zhihang-dev-secret-change-me && uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload"
timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo   Step 2/7: Interview Backend
echo ========================================
echo.

if not exist "apps\zhihang-agent-interview\interview-backend\venv" (
    echo [INFO] Creating Python virtual environment...
    cd apps\zhihang-agent-interview\interview-backend
    python -m venv venv
    cd ..\..\..
)

echo [INFO] Installing Interview Backend dependencies...
echo [INFO] This may take several minutes, please wait...
cd apps\zhihang-agent-interview\interview-backend
call venv\Scripts\activate.bat
python -m pip install --upgrade pip -q --timeout 120
pip install -r requirements.txt --timeout 120 -i https://mirrors.aliyun.com/pypi/simple/
pip install PyJWT --timeout 120 -i https://mirrors.aliyun.com/pypi/simple/
if errorlevel 1 (
    echo [WARN] First attempt failed, retrying with official PyPI...
    pip install -r requirements.txt --timeout 120 -i https://pypi.org/simple/
    pip install PyJWT --timeout 120 -i https://pypi.org/simple/
)
if errorlevel 1 (
    echo [ERROR] Installation failed!
    pause
    exit /b 1
)
cd ..\..\..

echo [OK] Starting Interview Backend...
start "Interview Backend (8000)" cmd /k "cd /d %PROJECT_ROOT%\apps\zhihang-agent-interview\interview-backend && call venv\Scripts\activate.bat && set AUTH_TOKEN_SECRET=zhihang-dev-secret-change-me && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo   Step 3/7: Jobseeker Frontend
echo ========================================
echo.

if not exist "apps\web-jobseeker\node_modules" (
    echo [INFO] Installing Jobseeker dependencies...
    cd apps\web-jobseeker
    call npm install --registry=https://registry.npmmirror.com
    cd ..\..
)

echo [OK] Starting Jobseeker Frontend...
start "Jobseeker Frontend (5173)" cmd /k "cd /d %PROJECT_ROOT%\apps\web-jobseeker && npm run dev"
timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo   Step 4/7: HR Frontend
echo ========================================
echo.

if not exist "apps\web-hr\node_modules" (
    echo [INFO] Installing HR dependencies...
    cd apps\web-hr
    call npm install --registry=https://registry.npmmirror.com
    cd ..\..
)

echo [OK] Starting HR Frontend...
start "HR Frontend (5175)" cmd /k "cd /d %PROJECT_ROOT%\apps\web-hr && npm run dev -- --port 5175"
timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo   Step 5/7: Interview Frontend
echo ========================================
echo.

if not exist "apps\zhihang-agent-interview\interview-frontend\node_modules" (
    echo [INFO] Installing Interview Frontend dependencies...
    cd apps\zhihang-agent-interview\interview-frontend
    call npm install --registry=https://registry.npmmirror.com
    cd ..\..\..
)

echo [OK] Starting Interview Frontend...
start "Interview Frontend (3001)" cmd /k "cd /d %PROJECT_ROOT%\apps\zhihang-agent-interview\interview-frontend && npm run dev"
timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo   Step 6/7: Admin Backend (Java Spring Boot)
echo ========================================
echo.

echo [INFO] Checking Java installation...
java -version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Java is not installed or not in PATH!
    echo [INFO] Please install JDK 17 or later from https://adoptium.net/
    pause
    exit /b 1
)

echo [INFO] Building Admin Backend with Maven...
cd apps\web-admin\zhihagn-admin\zhihangManager

if not exist "mvnw.cmd" (
    echo [ERROR] Maven wrapper not found!
    echo [INFO] Trying to use system Maven...
    mvn clean package -DskipTests
) else (
    call mvnw.cmd clean package -DskipTests
)

if errorlevel 1 (
    echo [ERROR] Maven build failed!
    pause
    cd ..\..\..
    exit /b 1
)

echo [OK] Starting Admin Backend on port 8090...
start "Admin Backend (8090)" cmd /k "cd /d %PROJECT_ROOT%\apps\web-admin\zhihagn-admin\zhihangManager && java -jar target\zhihangManager-0.0.1-SNAPSHOT.jar"
cd ..\..\..
timeout /t 5 /nobreak >nul

echo.
echo ========================================
echo   Step 7/7: Admin Frontend
echo ========================================
echo.

echo [INFO] Starting Admin Frontend on port 3000...
start "Admin Frontend (3000)" cmd /k "cd /d %PROJECT_ROOT%\apps\web-admin\zhihagn-admin\zhihang-admin && npm run dev"
timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo     All Services Started!
echo ========================================
echo.
echo Service URLs:
echo   API Gateway:          http://127.0.0.1:8080
echo   Swagger Docs:         http://127.0.0.1:8080/docs
echo.
echo   Interview Backend:    http://localhost:8000
echo   Swagger Docs:         http://localhost:8000/docs
echo.
echo   Jobseeker Frontend:   http://localhost:5173
echo   HR Frontend:          http://localhost:5175
echo   Interview Frontend:   http://localhost:3001
echo   Admin Backend:        http://localhost:8090
echo   Admin Frontend:       http://localhost:3000
echo.
echo SSO Test:
echo   1. Visit http://localhost:5173 and login
echo   2. Click the floating AI button on the right
echo   3. System will auto-redirect to interview system
echo.
echo Stop Services:
echo   Run scripts\stop_all.bat
echo.
echo NOTE: Keep all windows open. Close window to stop a service.
echo ========================================
echo.
pause
