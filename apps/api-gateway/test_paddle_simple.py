#!/usr/bin/env python3
"""简化版飞桨服务测试"""
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

print("="*60)
print("飞桨简历解析服务 - 快速测试")
print("="*60)

# 测试1: 导入模块
print("\n[测试1] 导入飞桨客户端...")
try:
    from apps.api_gateway.app.paddle_service import PaddleClient, PaddleConfig
    print("✅ 模块导入成功")
except Exception as e:
    print(f"❌ 模块导入失败: {e}")
    sys.exit(1)

# 测试2: 检查配置
print("\n[测试2] 检查API配置...")
config = PaddleConfig()
print(f"APP_ID: {config.APP_ID}")
print(f"API_KEY: {config.API_KEY[:10]}...")
print(f"SECRET_KEY: {config.SECRET_KEY[:10]}...")
print("✅ 配置加载成功")

# 测试3: 获取Token
print("\n[测试3] 获取Access Token...")
try:
    client = PaddleClient()
    token = client.get_access_token()
    if token:
        print(f"✅ Token获取成功 (长度: {len(token)})")
    else:
        print("❌ Token获取失败（返回None）")
        print("   可能原因: API密钥错误或网络问题")
except Exception as e:
    print(f"❌ Token获取异常: {e}")
    import traceback
    traceback.print_exc()

# 测试4: 本地解析器
print("\n[测试4] 测试本地解析器...")
try:
    from apps.api_gateway.app.parser import _local_parse_resume
    
    sample = """张三
13800138000
zhangsan@test.com
上海
求职意向: Python工程师
技能: Python, FastAPI, PostgreSQL"""
    
    result = _local_parse_resume(sample, "test.txt")
    print(f"✅ 本地解析成功")
    print(f"   姓名: {result.name}")
    print(f"   电话: {result.phone}")
    print(f"   邮箱: {result.email}")
    print(f"   城市: {result.city}")
    print(f"   岗位: {result.target_role}")
    print(f"   技能: {', '.join(result.skills)}")
except Exception as e:
    print(f"❌ 本地解析失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("测试完成！")
print("="*60)
