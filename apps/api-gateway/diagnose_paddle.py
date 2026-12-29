"""
飞桨API连接诊断工具

用于排查飞桨接口连接问题，提供详细的网络诊断信息。
"""
import socket
import ssl
import sys
from urllib.parse import urlparse

def test_dns_resolution(hostname):
    """测试DNS解析"""
    print(f"\n{'='*60}")
    print(f"1. DNS解析测试: {hostname}")
    print('='*60)
    try:
        ip = socket.gethostbyname(hostname)
        print(f"✅ DNS解析成功: {hostname} -> {ip}")
        return True, ip
    except socket.gaierror as e:
        print(f"❌ DNS解析失败: {e}")
        return False, None

def test_tcp_connection(hostname, port, timeout=10):
    """测试TCP连接"""
    print(f"\n{'='*60}")
    print(f"2. TCP连接测试: {hostname}:{port}")
    print('='*60)
    try:
        sock = socket.create_connection((hostname, port), timeout=timeout)
        sock.close()
        print(f"✅ TCP连接成功: {hostname}:{port}")
        return True
    except socket.timeout:
        print(f"❌ TCP连接超时: {hostname}:{port}")
        return False
    except ConnectionRefusedError:
        print(f"❌ 连接被拒绝: {hostname}:{port}")
        return False
    except Exception as e:
        print(f"❌ TCP连接失败: {e}")
        return False

def test_ssl_connection(hostname, port=443, timeout=10):
    """测试SSL/TLS连接"""
    print(f"\n{'='*60}")
    print(f"3. SSL/TLS连接测试: {hostname}:{port}")
    print('='*60)
    try:
        context = ssl.create_default_context()
        with context.wrap_socket(socket.socket(), server_hostname=hostname) as ssock:
            ssock.settimeout(timeout)
            ssock.connect((hostname, port))
            cert = ssock.getpeercert()
            print(f"✅ SSL握手成功")
            print(f"   证书颁发者: {cert['issuer']}")
            print(f"   有效期: {cert['notBefore']} - {cert['notAfter']}")
            return True
    except ssl.SSLError as e:
        print(f"❌ SSL错误: {e}")
        return False
    except Exception as e:
        print(f"❌ SSL连接失败: {e}")
        return False

def test_http_request(url, timeout=15):
    """测试HTTP请求"""
    print(f"\n{'='*60}")
    print(f"4. HTTP请求测试: {url}")
    print('='*60)
    try:
        import httpx
        # 尝试不使用代理直接访问
        with httpx.Client(timeout=timeout, proxies=None) as client:
            response = client.get(url)
            print(f"✅ HTTP请求成功: {response.status_code}")
            print(f"   响应头: {dict(response.headers)}")
            return True
    except ImportError:
        print("⚠️  httpx库未安装，跳过HTTP测试")
        return None
    except httpx.ProxyError as e:
        print(f"❌ 代理错误: {e}")
        print("   建议: 检查环境变量 HTTP_PROXY/HTTPS_PROXY")
        return False
    except httpx.ConnectError as e:
        print(f"❌ 连接错误: {e}")
        print("   建议: 可能需要配置网络代理")
        return False
    except Exception as e:
        print(f"❌ HTTP请求失败: {type(e).__name__}: {e}")
        return False

def check_proxy_config():
    """检查代理配置"""
    print(f"\n{'='*60}")
    print("5. 代理配置检查")
    print('='*60)
    import os
    
    proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy']
    found = False
    
    for var in proxy_vars:
        value = os.getenv(var)
        if value:
            print(f"✅ {var}={value}")
            found = True
    
    if not found:
        print("ℹ️  未检测到代理配置")
        print("   如果需要代理访问外网，请设置:")
        print("   Windows: set HTTP_PROXY=http://proxy_ip:port")
        print("   Linux/Mac: export HTTP_PROXY=http://proxy_ip:port")

def main():
    """主诊断流程"""
    print("\n" + "="*60)
    print("飞桨API连接诊断工具")
    print("="*60)
    
    # 飞桨API地址
    paddle_host = "aip.baidubce.com"
    paddle_url = f"https://{paddle_host}"
    
    parsed = urlparse(paddle_url)
    hostname = parsed.hostname
    port = parsed.port or 443
    
    results = []
    
    # 1. DNS解析
    dns_ok, ip = test_dns_resolution(hostname)
    results.append(("DNS解析", dns_ok))
    
    if not dns_ok:
        print("\n❌ DNS解析失败，请检查网络连接或hosts文件配置")
        sys.exit(1)
    
    # 2. TCP连接
    tcp_ok = test_tcp_connection(hostname, port)
    results.append(("TCP连接", tcp_ok))
    
    # 3. SSL连接
    if tcp_ok:
        ssl_ok = test_ssl_connection(hostname, port)
        results.append(("SSL连接", ssl_ok))
    else:
        results.append(("SSL连接", False))
    
    # 4. HTTP请求（获取Token）
    token_url = f"{paddle_url}/oauth/2.0/token?grant_type=client_credentials&client_id=your_paddle_api_key_here&client_secret=your_paddle_secret_key_here"
    http_ok = test_http_request(token_url)
    results.append(("HTTP请求", http_ok))
    
    # 5. 代理配置
    check_proxy_config()
    
    # 总结
    print("\n" + "="*60)
    print("诊断总结")
    print("="*60)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
    
    if all(r for _, r in results):
        print("\n✅ 所有测试通过！飞桨API应该可以正常访问")
    else:
        print("\n❌ 部分测试失败，请参考以下建议:")
        print("   1. 如果公司网络需要代理，请配置 HTTP_PROXY 和 HTTPS_PROXY 环境变量")
        print("   2. 检查防火墙是否阻止了对 aip.baidubce.com 的访问")
        print("   3. 尝试使用手机热点或其他网络环境测试")
        print("   4. 联系网络管理员确认是否需要特殊权限")

if __name__ == "__main__":
    main()
