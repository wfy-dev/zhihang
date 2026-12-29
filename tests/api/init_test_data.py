"""
职航系统接口自动化测试 - 测试数据初始化脚本
用途：在执行测试前，确保测试账号存在
"""
import requests
import time
from pathlib import Path

API_BASE_URL = "http://127.0.0.1:8080/api"

# 测试账号配置
TEST_ACCOUNTS = {
    "jobseeker": {
        "username": "test_user",
        "password": "Test@123",
        "phone": "13800138000",
    },
    "hr": {
        "username": "hr_user",
        "password": "Test@123",
        "phone": "13900139000",
    },
}


def check_api_health():
    """检查API服务是否正常运行"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False


def register_account(username, password, phone):
    """注册测试账号"""
    url = f"{API_BASE_URL}/auth/register"
    data = {
        "username": username,
        "password": password,
        "phone": phone,
    }
    
    try:
        response = requests.post(url, json=data, timeout=10)
        if response.status_code == 200:
            print(f"✅ 账号 [{username}] 注册成功")
            return True
        elif response.status_code == 400 and "已存在" in response.text:
            print(f"ℹ️  账号 [{username}] 已存在，跳过注册")
            return True
        else:
            print(f"❌ 账号 [{username}] 注册失败: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 账号 [{username}] 注册异常: {e}")
        return False


def login_account(username, password):
    """登录并获取Token"""
    url = f"{API_BASE_URL}/auth/login"
    data = {
        "account": username,  # API需要account字段
        "password": password,
    }
    
    try:
        response = requests.post(url, json=data, timeout=10)
        if response.status_code == 200:
            result = response.json()
            token = result.get("access_token") or result.get("token")
            print(f"✅ 账号 [{username}] 登录成功，Token: {token[:20]}...")
            return token
        else:
            print(f"❌ 账号 [{username}] 登录失败: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 账号 [{username}] 登录异常: {e}")
        return None


def main():
    print("=" * 60)
    print("🚀 职航系统测试数据初始化")
    print("=" * 60)
    print()
    
    # 1. 检查API服务
    print("【步骤 1/3】检查API服务状态...")
    if not check_api_health():
        print("❌ API服务未启动！请先运行: .\\scripts\\start_api_gateway.bat")
        return False
    print("✅ API服务正常运行")
    print()
    
    # 2. 注册测试账号
    print("【步骤 2/3】注册测试账号...")
    for role, account in TEST_ACCOUNTS.items():
        success = register_account(
            username=account["username"],
            password=account["password"],
            phone=account["phone"]
        )
        if not success:
            print(f"⚠️  警告: {role}账号注册失败，但将继续执行")
    print()
    
    # 3. 验证登录
    print("【步骤 3/3】验证账号登录...")
    for role, account in TEST_ACCOUNTS.items():
        token = login_account(account["username"], account["password"])
        if not token:
            print(f"⚠️  警告: {role}账号登录失败")
    print()
    
    print("=" * 60)
    print("✅ 测试数据初始化完成！")
    print("=" * 60)
    print()
    print("现在可以运行测试了:")
    print("  cd tests/api")
    print("  pytest -v test_auth.py")
    print()
    
    return True


if __name__ == "__main__":
    main()
