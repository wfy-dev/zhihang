"""直接测试飞桨API"""
import httpx
import sys

# Windows编码修复
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

url = "https://aip.baidubce.com/oauth/2.0/token"
params = {
    "grant_type": "client_credentials",
    "client_id": "your_paddle_api_key_here",
    "client_secret": "your_paddle_secret_key_here"
}

print("正在测试飞桨API...")
try:
    with httpx.Client(timeout=15) as client:
        response = client.get(url, params=params)
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {response.text[:500]}")
except Exception as e:
    print(f"错误: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
