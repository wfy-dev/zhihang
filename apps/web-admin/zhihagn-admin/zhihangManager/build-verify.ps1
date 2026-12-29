# 后端编译验证脚本
# PowerShell版本

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  后端项目编译验证" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$backendPath = "C:\Users\WFY52\zhihang\apps\web-admin\zhihagn-admin\zhihangManager"

# 检查路径是否存在
if (-not (Test-Path $backendPath)) {
    Write-Host "错误: 后端项目路径不存在: $backendPath" -ForegroundColor Red
    exit 1
}

Set-Location $backendPath

Write-Host "[1/3] 清理项目..." -ForegroundColor Yellow
mvn clean -q
if ($LASTEXITCODE -ne 0) {
    Write-Host "错误: mvn clean 失败" -ForegroundColor Red
    exit 1
}
Write-Host "清理完成" -ForegroundColor Green

Write-Host ""
Write-Host "[2/3] 编译项目..." -ForegroundColor Yellow
mvn compile -DskipTests
if ($LASTEXITCODE -ne 0) {
    Write-Host "错误: mvn compile 失败" -ForegroundColor Red
    Write-Host ""
    Write-Host "请检查以下文件是否有语法错误：" -ForegroundColor Yellow
    Write-Host "- AnnotationTask.java" -ForegroundColor Gray
    Write-Host "- AnnotationTaskMapper.java" -ForegroundColor Gray
    Write-Host "- AnnotationTaskService.java" -ForegroundColor Gray
    Write-Host "- AnnotationTaskServiceImpl.java" -ForegroundColor Gray
    Write-Host "- AnnotationTaskController.java" -ForegroundColor Gray
    Write-Host "- InterviewMonitorController.java" -ForegroundColor Gray
    exit 1
}
Write-Host "编译成功" -ForegroundColor Green

Write-Host ""
Write-Host "[3/3] 打包项目..." -ForegroundColor Yellow
mvn package -DskipTests -q
if ($LASTEXITCODE -ne 0) {
    Write-Host "错误: mvn package 失败" -ForegroundColor Red
    exit 1
}
Write-Host "打包成功" -ForegroundColor Green

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  验证通过！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "编译产物位置：" -ForegroundColor Yellow
Write-Host "$backendPath\target\*.jar" -ForegroundColor Gray
Write-Host ""
Write-Host "下一步：" -ForegroundColor Yellow
Write-Host "运行 'mvn spring-boot:run' 启动服务" -ForegroundColor White
Write-Host "或运行 '.\quick-start.ps1' 同时启动前后端" -ForegroundColor White
Write-Host ""
