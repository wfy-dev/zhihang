# 飞桨API连接诊断脚本 (PowerShell)
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "飞桨API连接诊断工具" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

$PaddleHost = "aip.baidubce.com"
$PaddleUrl = "https://aip.baidubce.com"

# 1. DNS解析测试
Write-Host "1. DNS解析测试: $PaddleHost" -ForegroundColor Yellow
try {
    $IP = [System.Net.Dns]::GetHostAddresses($PaddleHost) | Select-Object -First 1 -ExpandProperty IPAddressToString
    Write-Host "   ✅ DNS解析成功: $IP" -ForegroundColor Green
} catch {
    Write-Host "   ❌ DNS解析失败: $_" -ForegroundColor Red
    Write-Host "   建议: 检查网络连接或hosts文件" -ForegroundColor Gray
    exit 1
}

# 2. TCP连接测试
Write-Host "`n2. TCP连接测试: $PaddleHost`:443" -ForegroundColor Yellow
try {
    $TcpClient = New-Object System.Net.Sockets.TcpClient
    $Timeout = 10000
    $Connect = $TcpClient.BeginConnect($PaddleHost, 443, $null, $null)
    $Wait = $Connect.AsyncWaitHandle.WaitOne($Timeout, $false)
    
    if ($Wait) {
        $TcpClient.EndConnect($Connect)
        Write-Host "   ✅ TCP连接成功" -ForegroundColor Green
    } else {
        Write-Host "   ❌ TCP连接超时" -ForegroundColor Red
    }
    $TcpClient.Close()
} catch {
    Write-Host "   ❌ TCP连接失败: $_" -ForegroundColor Red
}

# 3. HTTPS请求测试（获取Token）
Write-Host "`n3. HTTPS请求测试（获取Access Token）" -ForegroundColor Yellow
$TokenUrl = "$PaddleUrl/oauth/2.0/token?grant_type=client_credentials&client_id=your_paddle_api_key_here&client_secret=your_paddle_secret_key_here"

try {
    $Response = Invoke-WebRequest -Uri $TokenUrl -Method GET -TimeoutSec 15 -UseBasicParsing
    Write-Host "   ✅ HTTPS请求成功: $($Response.StatusCode)" -ForegroundColor Green
    
    # 尝试解析JSON
    $Json = $Response.Content | ConvertFrom-Json
    if ($Json.access_token) {
        Write-Host "   ✅ Access Token获取成功" -ForegroundColor Green
        Write-Host "   Token: $($Json.access_token.Substring(0, [Math]::Min(20, $Json.access_token.Length)))..." -ForegroundColor Gray
    } else {
        Write-Host "   ⚠️  响应中缺少access_token字段" -ForegroundColor Yellow
        Write-Host "   响应内容: $($Response.Content)" -ForegroundColor Gray
    }
} catch {
    Write-Host "   ❌ HTTPS请求失败: $_" -ForegroundColor Red
    Write-Host "`n   可能的原因:" -ForegroundColor Yellow
    Write-Host "   1. 公司网络需要配置代理" -ForegroundColor Gray
    Write-Host "   2. 防火墙阻止了对百度AI平台的访问" -ForegroundColor Gray
    Write-Host "   3. SSL证书验证失败" -ForegroundColor Gray
    Write-Host "`n   解决方案:" -ForegroundColor Yellow
    Write-Host "   - 如果有代理，设置环境变量: `$env:HTTP_PROXY='http://proxy_ip:port'" -ForegroundColor Gray
    Write-Host "   - 尝试使用手机热点测试" -ForegroundColor Gray
    Write-Host "   - 联系网络管理员开放 aip.baidubce.com" -ForegroundColor Gray
}

# 4. 检查代理配置
Write-Host "`n4. 代理配置检查" -ForegroundColor Yellow
$HttpProxy = $env:HTTP_PROXY ?? $env:http_proxy
$HttpsProxy = $env:HTTPS_PROXY ?? $env:https_proxy

if ($HttpProxy -or $HttpsProxy) {
    Write-Host "   ✅ 检测到代理配置:" -ForegroundColor Green
    if ($HttpProxy) { Write-Host "      HTTP_PROXY=$HttpProxy" -ForegroundColor Gray }
    if ($HttpsProxy) { Write-Host "      HTTPS_PROXY=$HttpsProxy" -ForegroundColor Gray }
} else {
    Write-Host "   ℹ️  未检测到代理配置" -ForegroundColor Cyan
    Write-Host "   如果需要代理访问外网，请设置:" -ForegroundColor Gray
    Write-Host "   `$env:HTTP_PROXY='http://proxy_ip:port'" -ForegroundColor Gray
    Write-Host "   `$env:HTTPS_PROXY='http://proxy_ip:port'" -ForegroundColor Gray
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "诊断完成" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan
