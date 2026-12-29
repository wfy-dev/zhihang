"""飞桨API连接诊断工具 - 简化版"""
import socket
import ssl
import sys
import os

# 修复Windows控制台编码问题
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

def test_dns():
    """测试DNS解析"""
    print("\n" + "="*60)
    print("1. DNS解析测试: aip.baidubce.com")
    print("="*60)
    try:
        ip = socket.gethostbyname("aip.baidubce.com")
        print(f"✅ DNS解析成功: {ip}")
        return True, ip
    except Exception as e:
        print(f"❌ DNS解析失败: {e}")
        return False, None

def test_tcp(hostname, port=443):
    """测试TCP连接"""
    print("\n" + "="*60)
    print(f"2. TCP连接测试: {hostname}:{port}")
    print("="*60)
    try:
        sock = socket.create_connection((hostname, port), timeout=10)
        sock.close()
        print(f"✅ TCP连接成功")
        return True
    except socket.timeout:
        print(f"❌ TCP连接超时")
        return False
    except ConnectionRefusedError:
        print(f"❌ 连接被拒绝")
        return False
    except Exception as e:
        print(f"❌ TCP连接失败: {e}")
        return False

def test_ssl(hostname, port=443):
    """测试SSL连接"""
    print("\n" + "="*60)
    print(f"3. SSL/TLS连接测试: {hostname}:{port}")
    print("="*60)
    try:
        context = ssl.create_default_context()
        with context.wrap_socket(socket.socket(), server_hostname=hostname) as ssock:
            ssock.settimeout(10)
            ssock.connect((hostname, port))
            cert = ssock.getpeercert()
            print(f"✅ SSL握手成功")
            print(f"   证书颁发者: {cert['issuer']}")
            return True
    except Exception as e:
        print(f"❌ SSL连接失败: {e}")
        return False

def test_http():
    """测试HTTP请求（获取Token）"""
    print("\n" + "="*60)
    print("4. HTTP请求测试（获取Access Token）")
    print("="*60)
    
    url = "https://aip.baidubce.com/oauth/2.0/token"
    params = {
        "grant_type": "client_credentials",
        "client_id": "your_paddle_api_key_here",
        "client_secret": "your_paddle_secret_key_here"
    }
    
    # 检查代理配置
    print("\n5. 代理配置检查")
    print("-"*60)
    proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy']
    has_proxy = False
    for var in proxy_vars:
        value = os.getenv(var)
        if value:
            print(f"✅ {var}={value}")
            has_proxy = True
    if not has_proxy:
        print("ℹ️  未检测到代理配置")
    
    # 尝试HTTP请求
    print("\n发起HTTP请求...")
    try:
        import httpx
        # 先尝试不使用代理
        print("尝试直连（无代理）...")
        
        # 兼容不同版本的httpx
        try:
            # 新版httpx
            client_kwargs = {"timeout": 15}
            if hasattr(httpx, 'Mount') and hasattr(httpx, 'HTTPTransport'):
                client_kwargs['mounts'] = {}
            with httpx.Client(**client_kwargs) as client:
                response = client.get(url, params=params)
        except TypeError:
            # 旧版httpx
            with httpx.Client(timeout=15) as client:
                response = client.get(url, params=params)
            print(f"✅ HTTP请求成功: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if "access_token" in data:
                    token = data["access_token"]
                    print(f"✅ Access Token获取成功")
                    print(f"   Token: {token[:20]}...")
                    print(f"   有效期: {data.get('expires_in', 'N/A')}秒")
                    return True
                else:
                    print(f"⚠️  响应缺少access_token: {data}")
                    return False
            else:
                print(f"❌ HTTP状态码异常: {response.status_code}")
                return False
                
    except ImportError:
        print("⚠️  httpx库未安装")
        return None
    except httpx.ProxyError as e:
        print(f"❌ 代理错误: {e}")
        print("   建议: 检查代理配置是否正确")
        return False
    except httpx.ConnectError as e:
        print(f"❌ 连接错误: {e}")
        print("   可能原因:")
        print("   1. 需要配置网络代理才能访问外网")
        print("   2. 防火墙阻止了对百度AI平台的访问")
        print("   3. 网络连接异常")
        return False
    except Exception as e:
        print(f"❌ HTTP请求失败: {type(e).__name__}: {e}")
        import traceback
        print(traceback.format_exc())
        return False

def main():
    print("\n" + "="*60)
    print("飞桨API连接诊断工具")
    print("="*60)
    
    hostname = "aip.baidubce.com"
    
    # 执行诊断
    dns_ok, ip = test_dns()
    if not dns_ok:
        print("\n❌ DNS解析失败，请检查网络连接")
        sys.exit(1)
    
    tcp_ok = test_tcp(hostname)
    ssl_ok = test_ssl(hostname) if tcp_ok else False
    http_ok = test_http()
    
    # 总结
    print("\n" + "="*60)
    print("诊断总结")
    print("="*60)
    print(f"DNS解析: {'✅ 通过' if dns_ok else '❌ 失败'}")
    print(f"TCP连接: {'✅ 通过' if tcp_ok else '❌ 失败'}")
    print(f"SSL连接: {'✅ 通过' if ssl_ok else '❌ 失败'}")
    print(f"HTTP请求: {'✅ 通过' if http_ok else '❌ 失败'}")
    
    if http_ok:
        print("\n✅ 所有测试通过！飞桨API可以正常访问")
    else:
        print("\n❌ 飞桨API连接失败")
        print("\n建议的解决方案:")
        print("1. 如果公司网络需要代理，设置环境变量:")
        print("   Windows PowerShell:")
        print("   $env:HTTP_PROXY='http://proxy_ip:port'")
        print("   $env:HTTPS_PROXY='http://proxy_ip:port'")
        print("\n2. 检查防火墙/杀毒软件是否阻止了Python访问外网")
        print("\n3. 联系网络管理员开放 aip.baidubce.com 的访问权限")
        print("\n4. 暂时使用本地解析器（当前已自动降级，功能可用）")

if __name__ == "__main__":
    main()
