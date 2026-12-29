# AI管理模块前后端联调快速启动脚本
# PowerShell版本

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  AI管理模块前后端联调启动脚本" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 项目根目录
$backendPath = "C:\Users\WFY52\zhihang\apps\web-admin\zhihagn-admin\zhihangManager"
$frontendPath = "C:\Users\WFY52\zhihang\apps\web-admin\zhihagn-admin\zhihang-admin"

# 检查后端项目是否存在
if (-not (Test-Path $backendPath)) {
    Write-Host "错误: 后端项目路径不存在: $backendPath" -ForegroundColor Red
    exit 1
}

# 检查前端项目是否存在
if (-not (Test-Path $frontendPath)) {
    Write-Host "错误: 前端项目路径不存在: $frontendPath" -ForegroundColor Red
    exit 1
}

Write-Host "[1/4] 启动后端服务..." -ForegroundColor Yellow
Write-Host "路径: $backendPath" -ForegroundColor Gray

# 启动后端（在新窗口中）
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendPath'; Write-Host '正在启动后端服务...' -ForegroundColor Green; mvn spring-boot:run" -WindowStyle Normal

Write-Host "后端服务已启动（新窗口）" -ForegroundColor Green
Write-Host "等待后端服务启动完成（约30秒）..." -ForegroundColor Gray
Start-Sleep -Seconds 30

Write-Host ""
Write-Host "[2/4] 启动前端服务..." -ForegroundColor Yellow
Write-Host "路径: $frontendPath" -ForegroundColor Gray

# 启动前端（在新窗口中）
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$frontendPath'; Write-Host '正在启动前端服务...' -ForegroundColor Green; npm run dev" -WindowStyle Normal

Write-Host "前端服务已启动（新窗口）" -ForegroundColor Green

Write-Host ""
Write-Host "[3/4] 验证服务状态..." -ForegroundColor Yellow

# 等待5秒让前端启动
Start-Sleep -Seconds 5

# 检查后端端口
try {
    $backendResponse = Invoke-WebRequest -Uri "http://localhost:8088/api/admin/ai/annotation/task/list?pageNum=1&pageSize=1" -TimeoutSec 5 -ErrorAction Stop
    Write-Host "后端服务状态: 正常 (HTTP $($backendResponse.StatusCode))" -ForegroundColor Green
} catch {
    Write-Host "后端服务状态: 异常 - 请检查后端窗口是否有错误" -ForegroundColor Red
}

# 检查前端端口（通常是5173）
try {
    $frontendResponse = Invoke-WebRequest -Uri "http://localhost:5173" -TimeoutSec 5 -ErrorAction Stop
    Write-Host "前端服务状态: 正常 (HTTP $($frontendResponse.StatusCode))" -ForegroundColor Green
} catch {
    Write-Host "前端服务状态: 异常 - 请检查前端窗口是否有错误" -ForegroundColor Red
}

Write-Host ""
Write-Host "[4/4] 打开浏览器..." -ForegroundColor Yellow

# 打开前端页面
Start-Process "http://localhost:5173"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  启动完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "下一步操作：" -ForegroundColor Yellow
Write-Host "1. 在浏览器中访问前端页面" -ForegroundColor White
Write-Host "2. 导航到：系统管理 > AI管理" -ForegroundColor White
Write-Host "3. 测试各个功能模块" -ForegroundColor White
Write-Host "4. 参考联调测试清单文档进行检查" -ForegroundColor White
Write-Host ""
Write-Host "文档位置：" -ForegroundColor Yellow
Write-Host "$backendPath\INTEGRATION_TEST_CHECKLIST.md" -ForegroundColor Gray
Write-Host ""
Write-Host "按任意键关闭此窗口..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
