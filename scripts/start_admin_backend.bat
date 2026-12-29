@echo off
chcp 65001 >nul

:: ========================================
::   Admin管理后台 启动脚本
::   端口: 8081 (Spring Boot)
:: ========================================

title Admin管理后台 (8081)

set "PROJECT_ROOT=%~dp0.."
cd /d "%PROJECT_ROOT%\apps\web-admin\zhihagn-admin\zhihangManager"

echo.
echo ========================================
echo   Admin管理后台 启动中...
echo ========================================
echo.

:: 检查是否已编译
if not exist "target\*.jar" (
    echo [提示] 项目未编译，正在编译...
    echo [提示] 这可能需要几分钟时间...
    call mvnw.cmd clean package -DskipTests
)

:: 查找jar文件
for %%f in (target\*.jar) do (
    set JAR_FILE=%%f
    goto :found
)

echo [错误] 未找到可执行的JAR文件
pause
exit /b 1

:found
echo [启动] Admin管理后台 运行在 http://localhost:8081
echo.
echo 按 Ctrl+C 停止服务
echo.

:: 启动Spring Boot应用
java -jar "%JAR_FILE%"
