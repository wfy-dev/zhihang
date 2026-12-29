"""
职航系统接口自动化测试 - 核心工具类
"""
import requests
from typing import Optional, Dict, Any
from conftest import API_BASE_URL, REQUEST_TIMEOUT


class APIClient:
    """API客户端封装"""
    
    def __init__(self, base_url: str = API_BASE_URL):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.timeout = REQUEST_TIMEOUT
        self.token: Optional[str] = None
    
    def set_token(self, token: str):
        """设置认证Token"""
        self.token = token
        self.session.headers.update({"Authorization": f"Bearer {token}"})
    
    def clear_token(self):
        """清除Token"""
        self.token = None
        self.session.headers.pop("Authorization", None)
    
    def request(
        self,
        method: str,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        files: Optional[Dict] = None,
        expected_status: int = 200
    ) -> requests.Response:
        """
        发送HTTP请求
        
        Args:
            method: HTTP方法 (GET, POST, PUT, DELETE等)
            endpoint: API端点路径
            json_data: JSON请求体
            params: URL查询参数
            files: 文件上传
            expected_status: 期望的状态码
            
        Returns:
            requests.Response对象
        """
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                json=json_data,
                params=params,
                files=files,
                timeout=REQUEST_TIMEOUT
            )
            
            # 如果状态码不符合预期，抛出异常
            if response.status_code != expected_status:
                raise AssertionError(
                    f"Expected status {expected_status}, got {response.status_code}. "
                    f"Response: {response.text[:500]}"
                )
            
            return response
            
        except requests.exceptions.RequestException as e:
            raise AssertionError(f"Request failed: {str(e)}")
    
    def get(self, endpoint: str, **kwargs) -> requests.Response:
        """GET请求"""
        return self.request("GET", endpoint, **kwargs)
    
    def post(self, endpoint: str, **kwargs) -> requests.Response:
        """POST请求"""
        return self.request("POST", endpoint, **kwargs)
    
    def put(self, endpoint: str, **kwargs) -> requests.Response:
        """PUT请求"""
        return self.request("PUT", endpoint, **kwargs)
    
    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        """DELETE请求"""
        return self.request("DELETE", endpoint, **kwargs)


class AuthHelper:
    """认证辅助类"""
    
    def __init__(self, client: APIClient):
        self.client = client
    
    def login(self, account: str, password: str) -> str:
        """
        用户登录并获取Token
        
        Args:
            account: 账号（用户名/手机号/邮箱）
            password: 密码
            
        Returns:
            JWT Token字符串
        """
        response = self.client.post(
            "/auth/login",
            json_data={"account": account, "password": password},
            expected_status=200
        )
        
        data = response.json()
        # API直接返回access_token，不在data字段中
        token = data.get("access_token") or data.get("token")
        
        if not token:
            raise AssertionError(f"Login successful but no token returned. Response: {data}")
        
        self.client.set_token(token)
        return token
    
    def register(self, username: str, password: str, phone: str = None, expected_status: int = 201) -> Dict[str, Any]:
        """
        用户注册
        
        Args:
            username: 用户名
            password: 密码
            phone: 手机号（可选）
            expected_status: 预期状态码，默认201
            
        Returns:
            注册响应数据
        """
        payload = {
            "username": username,
            "password": password
        }
        if phone:
            payload["phone"] = phone
        
        response = self.client.post(
            "/auth/register",
            json_data=payload,
            expected_status=expected_status
        )
        
        return response.json()
