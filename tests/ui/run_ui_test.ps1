# 职航系统 - UI自动化测试启动脚本
# 使用方法: .\run_ui_test.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  职航系统UI自动化测试工具" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查Selenium是否安装
Write-Host "📦 检查依赖..." -ForegroundColor Yellow
try {
    python -c "import selenium; print('✅ Selenium已安装')" 2>&1
} catch {
    Write-Host "❌ Selenium未安装，正在安装..." -ForegroundColor Red
    pip install selenium==4.15.2 webdriver-manager==4.0.1
}

Write-Host ""
Write-Host "请选择测试范围:" -ForegroundColor Cyan
Write-Host "1. 求职者端UI测试" -ForegroundColor White
Write-Host "2. HR端UI测试" -ForegroundColor White
Write-Host "3. AI面试官UI测试" -ForegroundColor White
Write-Host "4. Admin端UI测试" -ForegroundColor White
Write-Host "5. 全部UI测试" -ForegroundColor White
Write-Host ""

$choice = Read-Host "请输入选项 (1-5)"

switch ($choice) {
    "1" {
        $testFile = "tests/ui/test_ui_automation.py::TestJobSeekerUI"
        $scenario = "求职者端UI测试"
    }
    "2" {
        $testFile = "tests/ui/test_ui_automation.py::TestHRUI"
        $scenario = "HR端UI测试"
    }
    "3" {
        $testFile = "tests/ui/test_ui_automation.py::TestAIInterviewerUI"
        $scenario = "AI面试官UI测试"
    }
    "4" {
        $testFile = "tests/ui/test_ui_automation.py::TestAdminUI"
        $scenario = "Admin端UI测试"
    }
    "5" {
        $testFile = "tests/ui/test_ui_automation.py"
        $scenario = "全部UI测试"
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
Write-Host "浏览器: Chrome (自动下载驱动)" -ForegroundColor White
Write-Host "显示模式: 有头模式 (可见浏览器窗口)" -ForegroundColor White
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 确认开始测试
$confirm = Read-Host "确认开始测试? (y/n)"
if ($confirm -ne "y") {
    Write-Host "❌ 测试已取消" -ForegroundColor Red
    exit
}

Write-Host ""
Write-Host "🚀 开始UI自动化测试..." -ForegroundColor Green
Write-Host "💡 提示: 测试过程中会打开Chrome浏览器，请勿关闭" -ForegroundColor Yellow
Write-Host ""

# 执行测试
cd tests/ui
pytest $testFile -v --html=reports/test_report_ui.html --self-contained-html

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  测试完成" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📊 测试报告: tests/ui/reports/test_report_ui.html" -ForegroundColor Yellow
Write-Host ""
Write-Host "💡 提示: 在浏览器中打开HTML报告查看详细结果" -ForegroundColor Cyan
Write-Host ""
