@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

:: ========================================
::   Zhihang Project - Stop All Services
::   Stop all frontend and backend services
:: ========================================

title Zhihang Project - Stop All Services

echo.
echo ========================================
echo         Stop All Services
echo ========================================
echo.
echo Services to stop:
echo   [0] MinIO Object Storage     - Port 9000
echo   [1] API Gateway              - Port 8080
echo   [2] Interview Backend        - Port 8001
echo   [3] Jobseeker Frontend       - Port 5174
echo   [4] HR Frontend              - Port 5175
echo   [5] Interview Frontend       - Port 3001
echo   [6] Admin Backend            - Port 8090
echo   [7] Admin Frontend           - Port 3000
echo.
echo Press any key to start stopping... (Ctrl+C to cancel)
pause >nul

echo.
echo ========================================
echo   Stopping services...
echo ========================================
echo.

:: Function to stop service by port
call :stop_port 8080 "API Gateway"
call :stop_port 8001 "Interview Backend"
call :stop_port 5174 "Jobseeker Frontend"
call :stop_port 5175 "HR Frontend"
call :stop_port 3001 "Interview Frontend"
call :stop_port 8090 "Admin Backend"
call :stop_port 3000 "Admin Frontend"

:: Stop MinIO process explicitly
echo [INFO] Stopping MinIO Object Storage...
taskkill /F /IM minio.exe /T >nul 2>&1
echo [SUCCESS] Stopped MinIO.

:: Extra cleanup: stop related processes
echo.
echo [Cleanup] Checking for remaining processes...
echo.

set /p CLEANUP="Do you want to clean up all node, uvicorn, and java processes? (Y/N): "

if /i "%CLEANUP%"=="Y" (
    echo.
    echo [Cleanup] Cleaning up uvicorn processes...
    taskkill /F /IM uvicorn.exe >nul 2>&1
    if errorlevel 1 (
        echo   [Info] No uvicorn processes found
    ) else (
        echo   [OK] Uvicorn processes cleaned up
    )

    echo [Cleanup] Cleaning up node processes...
    taskkill /F /IM node.exe >nul 2>&1
    if errorlevel 1 (
        echo   [Info] No node processes found
    ) else (
        echo   [OK] Node processes cleaned up
    )

    echo [Cleanup] Cleaning up java processes...
    taskkill /F /IM java.exe >nul 2>&1
    if errorlevel 1 (
        echo   [Info] No java processes found
    ) else (
        echo   [OK] Java processes cleaned up
    )
)

echo.
echo ========================================
echo         All services stopped!
echo ========================================
echo.
pause
goto :eof

:: Function to stop service by port
:stop_port
setlocal
set "port=%~1"
set "name=%~2"

echo [%port%] Stopping %name%...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :%port% ^| findstr LISTENING') do (
    taskkill /F /PID %%a >nul 2>&1
    if !errorlevel! equ 0 (
        echo   [OK] Stopped process PID=%%a
    ) else (
        echo   [Failed] Could not stop process PID=%%a
    )
)
timeout /t 1 /nobreak >nul
endlocal
goto :eof
