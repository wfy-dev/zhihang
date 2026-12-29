"""测试新的飞桨API凭证"""
import httpx
import sys
import json

if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# 你提供的凭证
API_KEY = "your_paddle_api_key_here"
SECRET_KEY = "your_paddle_secret_key_here"

print("="*60)
print("测试飞桨API凭证")
print("="*60)
print(f"\nAPI_KEY: {API_KEY}")
print(f"SECRET_KEY: {SECRET_KEY}")
print(f"长度检查:")
print(f"  API_KEY长度: {len(API_KEY)} (预期: 20)")
print(f"  SECRET_KEY长度: {len(SECRET_KEY)} (预期: 32)")

# 检查可能的字符混淆
print(f"\n字符检查:")
print(f"  API_KEY第15位: '{API_KEY[14]}' (应该是数字0)")
print(f"  API_KEY包含字母O: {'O' in API_KEY}")
print(f"  API_KEY包含数字0: {'0' in API_KEY}")

url = "https://aip.baidubce.com/oauth/2.0/token"
params = {
    "grant_type": "client_credentials",
    "client_id": API_KEY,
    "client_secret": SECRET_KEY
}

print(f"\n发起请求...")
print(f"URL: {url}")
print(f"参数: grant_type=client_credentials&client_id={API_KEY}&client_secret={'*' * len(SECRET_KEY)}")

try:
    with httpx.Client(timeout=15) as client:
        response = client.get(url, params=params)
        
    print(f"\n响应状态码: {response.status_code}")
    print(f"响应头: {dict(response.headers)}")
    
    try:
        data = response.json()
        print(f"\n响应内容（格式化）:")
        print(json.dumps(data, indent=2, ensure_ascii=False))
        
        if "access_token" in data:
            print(f"\n✅ 成功！Access Token: {data['access_token'][:30]}...")
            print(f"   有效期: {data.get('expires_in', 'N/A')}秒")
        elif "error" in data:
            print(f"\n❌ 错误: {data['error']}")
            print(f"   详情: {data.get('error_description', 'N/A')}")
            
    except Exception as e:
        print(f"\n解析响应失败: {e}")
        print(f"原始响应: {response.text[:500]}")
        
except Exception as e:
    print(f"\n请求失败: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("提示: 如果仍然返回401，可能原因:")
print("  1. API_KEY或SECRET_KEY复制时有空格")
print("  2. 应用尚未激活或已过期")
print("  3. IP白名单限制")
print("  4. 需要重新在百度云平台创建应用")
print("="*60)
