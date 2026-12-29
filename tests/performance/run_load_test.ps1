# 职航系统 - 压力测试启动脚本
# 使用方法: .\run_load_test.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  职航系统压力测试工具" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查Locust是否安装
Write-Host "📦 检查依赖..." -ForegroundColor Yellow
try {
    $locustVersion = locust --version 2>&1
    Write-Host "✅ Locust已安装: $locustVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Locust未安装，正在安装..." -ForegroundColor Red
    pip install locust==2.20.1
}

Write-Host ""
Write-Host "请选择测试场景:" -ForegroundColor Cyan
Write-Host "1. 轻度负载测试 (50用户, 10并发)" -ForegroundColor White
Write-Host "2. 中度负载测试 (200用户, 50并发)" -ForegroundColor White
Write-Host "3. 重度负载测试 (500用户, 100并发)" -ForegroundColor White
Write-Host "4. 极限压力测试 (1000用户, 200并发)" -ForegroundColor White
Write-Host "5. API限流测试 (快速请求触发限流)" -ForegroundColor White
Write-Host "6. 自定义配置" -ForegroundColor White
Write-Host ""

$choice = Read-Host "请输入选项 (1-6)"

switch ($choice) {
    "1" {
        $users = 50
        $spawnRate = 10
        $duration = "60s"
        $scenario = "轻度负载测试"
    }
    "2" {
        $users = 200
        $spawnRate = 50
        $duration = "120s"
        $scenario = "中度负载测试"
    }
    "3" {
        $users = 500
        $spawnRate = 100
        $duration = "180s"
        $scenario = "重度负载测试"
    }
    "4" {
        $users = 1000
        $spawnRate = 200
        $duration = "300s"
        $scenario = "极限压力测试"
    }
    "5" {
        $users = 100
        $spawnRate = 50
        $duration = "60s"
        $scenario = "API限流测试"
        $userClass = "APIGatewayStressTest"
    }
    "6" {
        $users = Read-Host "请输入用户数"
        $spawnRate = Read-Host "请输入每秒启动用户数"
        $duration = Read-Host "请输入测试时长 (如: 60s, 2m)"
        $scenario = "自定义测试"
    }
    default {
        Write-Host "❌ 无效选项" -ForegroundColor Red
        exit
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  测试配置" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "测试场景: $scenario" -ForegroundColor White
Write-Host "用户总数: $users" -ForegroundColor White
Write-Host "启动速率: $spawnRate 用户/秒" -ForegroundColor White
Write-Host "测试时长: $duration" -ForegroundColor White
Write-Host "目标服务器: http://127.0.0.1:8080" -ForegroundColor White
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 确认开始测试
$confirm = Read-Host "确认开始测试? (y/n)"
if ($confirm -ne "y") {
    Write-Host "❌ 测试已取消" -ForegroundColor Red
    exit
}

Write-Host ""
Write-Host "🚀 开始压力测试..." -ForegroundColor Green
Write-Host ""

# 构建Locust命令
$locustCmd = "locust -f tests/performance/locustfile.py --host http://127.0.0.1:8080 --users $users --spawn-rate $spawnRate --run-time $duration --headless --csv reports/load_test_results"

if ($choice -eq "5") {
    $locustCmd += " --only-summary"
}

Write-Host "执行命令: $locustCmd" -ForegroundColor Gray
Write-Host ""

# 执行测试
try {
    Invoke-Expression $locustCmd
} catch {
    Write-Host ""
    Write-Host "❌ 测试执行失败: $_" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  测试完成" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📊 测试结果文件:" -ForegroundColor Yellow
Write-Host "  - reports/load_test_results_stats.csv" -ForegroundColor White
Write-Host "  - reports/load_test_results_failures.csv" -ForegroundColor White
Write-Host ""
Write-Host "💡 提示: 可以使用Excel打开CSV文件查看详细数据" -ForegroundColor Cyan
Write-Host ""
