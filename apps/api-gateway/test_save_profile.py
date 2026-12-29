"""测试简历保存接口"""
import requests
import json

# 后端API地址
API_BASE = "http://127.0.0.1:8080"

def test_health():
    """测试健康检查"""
    print("=" * 60)
    print("1. 测试健康检查")
    print("=" * 60)
    try:
        response = requests.get(f"{API_BASE}/api/health")
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        return False

def test_cors():
    """测试CORS配置"""
    print("\n" + "=" * 60)
    print("2. 测试CORS配置")
    print("=" * 60)
    try:
        response = requests.options(
            f"{API_BASE}/api/resume/profile",
            headers={
                "Origin": "http://localhost:5174",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Authorization,Content-Type",
            }
        )
        print(f"状态码: {response.status_code}")
        print(f"CORS头 - Access-Control-Allow-Origin: {response.headers.get('access-control-allow-origin')}")
        print(f"CORS头 - Access-Control-Allow-Methods: {response.headers.get('access-control-allow-methods')}")
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        return False

def test_save_without_auth():
    """测试未认证的请求（应该返回401）"""
    print("\n" + "=" * 60)
    print("3. 测试未认证请求（预期401）")
    print("=" * 60)
    try:
        profile_data = {
            "name": "测试用户",
            "phone": "13800138000",
            "email": "test@example.com",
            "city": "北京",
            "target_role": "软件工程师",
            "skills": ["Python", "Java"],
            "educations": [],
            "projects": [],
            "certifications": [],
            "target_salary": {"min": 10000, "max": 20000},
            "source_file_name": "test_resume.pdf"
        }
        response = requests.post(
            f"{API_BASE}/api/resume/profile",
            json=profile_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json() if response.status_code != 200 else '成功'}")
        return response.status_code == 401
    except Exception as e:
        print(f"❌ 失败: {e}")
        return False

if __name__ == "__main__":
    print("\n🔍 开始测试后端接口\n")
    test_health()
    test_cors()
    test_save_without_auth()
    print("\n" + "=" * 60)
    print("✅ 基础测试完成")
    print("=" * 60)
    print("\n💡 提示: 要测试完整的保存功能，需要先在浏览器中登录获取JWT token")
    print("   然后使用 token 发送 POST 请求到 /api/resume/profile")
