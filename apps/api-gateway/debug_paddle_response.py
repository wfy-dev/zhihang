"""调试飞桨API响应"""
import sys
import os
import json

if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

sys.path.insert(0, os.path.dirname(__file__))

from app.paddle_service import PaddleClient

print("="*60)
print("调试飞桨API解析")
print("="*60)

sample_resume = """
张三
电话: 13800138000
邮箱: zhangsan@example.com

求职意向: Python工程师
期望城市: 北京

技能:
- Python编程
- Django框架
- MySQL数据库
"""

client = PaddleClient()

# 清除Token缓存
from app.paddle_service import TokenCache
TokenCache._token = None
TokenCache._expires_at = 0

print("\n获取Access Token...")
token = client.get_access_token()

if not token:
    print("❌ 获取Token失败")
    sys.exit(1)

print(f"✅ Token获取成功: {token[:30]}...")

print("\n调用简历解析API...")
print("-"*60)

try:
    result = client.parse_resume(sample_resume, "test.pdf")
    
    if result:
        print("\n✅ 解析成功！")
        print(f"姓名: {result.name}")
        print(f"电话: {result.phone}")
        print(f"邮箱: {result.email}")
    else:
        print("\n⚠️  解析返回None（降级到本地解析）")
        
except Exception as e:
    print(f"\n❌ 异常: {e}")
    import traceback
    traceback.print_exc()
