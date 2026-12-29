"""
职航系统接口自动化测试 - 用户认证模块
测试范围：注册、登录、Token验证
"""
import pytest
import time
from utils import APIClient, AuthHelper
from conftest import TEST_ACCOUNTS


@pytest.fixture(scope="module")
def api_client():
    """创建API客户端实例"""
    return APIClient()


@pytest.fixture(scope="module")
def auth_helper(api_client):
    """创建认证辅助类实例"""
    return AuthHelper(api_client)


class TestUserRegistration:
    """用户注册测试类"""
    
    def test_register_with_valid_data(self, auth_helper):
        """TC-REG-001: 使用有效数据注册新用户"""
        timestamp = int(time.time())
        username = f"test_user_{timestamp}"
        password = "Test@123"
        
        response = auth_helper.register(
            username=username,
            password=password,
            phone=f"138{timestamp % 100000000:08d}",
            expected_status=201  # API返回201 Created
        )
        
        # API直接返回用户信息，不在data字段中
        assert "user_id" in response.get("user", {})
        print(f"✅ 注册成功，用户ID: {response['user']['user_id']}")
    
    def test_register_duplicate_username(self, auth_helper):
        """TC-REG-002: 重复用户名注册应失败"""
        # 先注册一个用户
        timestamp = int(time.time())
        username = f"test_dup_{timestamp}"
        password = "Test@123"
        phone = f"139{timestamp % 100000000:08d}"
        
        auth_helper.register(username=username, password=password, phone=phone)
        
        # 尝试用相同用户名再次注册，应该返回400
        with pytest.raises(AssertionError) as exc_info:
            auth_helper.register(username=username, password=password, phone=phone)
        
        # 检查错误响应包含400或用户名已存在
        error_msg = str(exc_info.value).lower()
        assert "400" in error_msg or "username" in error_msg or "存在" in str(exc_info.value)
        print("✅ 重复用户名注册被正确拒绝")
    
    def test_register_weak_password(self, auth_helper):
        """TC-REG-003: 弱密码注册应失败"""
        timestamp = int(time.time())
        username = f"test_weak_{timestamp}"
        weak_password = "123"  # 太短
        
        with pytest.raises(AssertionError) as exc_info:
            auth_helper.register(username=username, password=weak_password)
        
        # 应该返回400或422状态码
        assert any(code in str(exc_info.value) for code in ["400", "422"])
        print("✅ 弱密码注册被正确拒绝")
    
    def test_register_missing_required_fields(self, api_client):
        """TC-REG-004: 缺少必填字段应失败"""
        response = api_client.post(
            "/auth/register",
            json_data={"username": "test_incomplete"},  # 缺少password
            expected_status=422  # FastAPI验证失败返回422
        )
        
        assert response.status_code == 422
        print("✅ 缺少必填字段被正确拒绝")


class TestUserLogin:
    """用户登录测试类"""
    
    def test_login_with_valid_credentials(self, auth_helper):
        """TC-LOGIN-001: 使用正确凭据登录"""
        account = TEST_ACCOUNTS["jobseeker"]
        
        token = auth_helper.login(
            account=account["username"],
            password=account["password"]
        )
        
        assert token is not None
        assert len(token) > 0
        print(f"✅ 登录成功，Token长度: {len(token)}")
    
    def test_login_with_wrong_password(self, api_client):
        """TC-LOGIN-002: 错误密码登录应失败"""
        account = TEST_ACCOUNTS["jobseeker"]
        
        with pytest.raises(AssertionError) as exc_info:
            api_client.post(
                "/auth/login",
                json_data={
                    "username": account["username"],
                    "password": "wrong_password"
                },
                expected_status=401
            )
        
        assert "401" in str(exc_info.value)
        print("✅ 错误密码登录被正确拒绝")
    
    def test_login_with_nonexistent_user(self, api_client):
        """TC-LOGIN-003: 不存在的用户登录应失败"""
        with pytest.raises(AssertionError) as exc_info:
            api_client.post(
                "/auth/login",
                json_data={
                    "username": "nonexistent_user_xyz",
                    "password": "Test@123"
                },
                expected_status=401
            )
        
        assert "401" in str(exc_info.value)
        print("✅ 不存在用户登录被正确拒绝")
    
    def test_login_response_contains_token(self, auth_helper):
        """TC-LOGIN-004: 登录响应应包含Token"""
        account = TEST_ACCOUNTS["jobseeker"]
        
        token = auth_helper.login(
            account=account["username"],
            password=account["password"]
        )
        
        # Token应该是JWT格式（至少有一段分隔符）
        assert "." in token
        assert len(token) > 50  # JWT Token通常较长
        print(f"✅ Token格式正确，长度: {len(token)}")


class TestTokenValidation:
    """Token验证测试类"""
    
    def test_access_protected_endpoint_with_valid_token(self, auth_helper, api_client):
        """TC-TOKEN-001: 使用有效Token访问受保护端点"""
        account = TEST_ACCOUNTS["jobseeker"]
        token = auth_helper.login(
            account=account["username"],
            password=account["password"]
        )
        
        # 访问需要认证的端点
        response = api_client.get("/auth/me", expected_status=200)
        data = response.json()
        
        # API直接返回用户信息
        assert "user_id" in data
        assert data["username"] == account["username"]
        print(f"✅ Token验证成功，用户ID: {data['user_id']}")
    
    def test_access_protected_endpoint_without_token(self, api_client):
        """TC-TOKEN-002: 无Token访问受保护端点应失败"""
        api_client.clear_token()
        
        # 无Token访问应该返回401
        response = api_client.get("/auth/me", expected_status=401)
        
        assert response.status_code == 401
        print("✅ 无Token访问被正确拒绝（401）")
    
    def test_access_protected_endpoint_with_invalid_token(self, api_client):
        """TC-TOKEN-003: 无效Token访问应失败"""
        api_client.set_token("invalid_token_xyz_123")
        
        # 无效Token访问应该返回401
        response = api_client.get("/auth/me", expected_status=401)
        
        assert response.status_code == 401
        print("✅ 无效Token访问被正确拒绝（401）")


class TestUserRolePermission:
    """用户角色权限测试类"""
    
    def test_jobseeker_cannot_access_hr_endpoint(self, auth_helper, api_client):
        """TC-PERM-001: 求职者不能访问HR端点"""
        # 以求职者身份登录
        jobseeker_account = TEST_ACCOUNTS["jobseeker"]
        auth_helper.login(
            account=jobseeker_account["username"],
            password=jobseeker_account["password"]
        )
        
        # 尝试访问HR端点（使用实际存在的端点）
        # 应该返回403 Forbidden或404 Not Found（取决于API实现）
        response = api_client.get("/hr/talent/search", expected_status=403)
        
        assert response.status_code == 403
        print("✅ 求职者访问HR端点被正确拒绝（403）")
    
    def test_hr_cannot_access_admin_endpoint(self, auth_helper, api_client):
        """TC-PERM-002: HR不能访问Admin端点"""
        # 以HR身份登录
        hr_account = TEST_ACCOUNTS["hr"]
        auth_helper.login(
            account=hr_account["username"],
            password=hr_account["password"]
        )
        
        # 尝试访问Admin端点（使用实际存在的端点）
        response = api_client.get("/admin/data-claim/pending-claims", expected_status=403)
        
        assert response.status_code == 403
        print("✅ HR访问Admin端点被正确拒绝（403）")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--html=reports/auth_test_report.html"])
