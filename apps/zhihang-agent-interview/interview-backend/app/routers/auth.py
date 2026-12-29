from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import psycopg2  # 或者你正在使用的 asyncpg / SQLAlchemy
from psycopg2.extras import RealDictCursor
import base64
import json
import os
import hmac
import hashlib
import time

router = APIRouter()

class UserSchema(BaseModel):
    username: str
    password: str

class LoginRequest(BaseModel):
    username: str
    password: str

class SSOTokenRequest(BaseModel):
    token: str


# JWT共享密钥（需要与主项目保持一致）
JWT_SECRET = "ZhihangProjectSecretKeyMustBeVeryLongAndSecure_ZhihangProjectSecretKeyMustBeVeryLongAndSecure"
JWT_ALGORITHM = "HS256"

# 假设这是你的数据库连接配置（从你的 SQL 文件中提取的连接信息）
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "database": os.getenv("DB_NAME", "zhihang"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "123456"),
    "port": int(os.getenv("DB_PORT", "5432"))
}


@router.post("/auth/login")
async def login(req: LoginRequest):
    if not req.username or not req.password:
        raise HTTPException(status_code=400, detail="用户名和密码不能为空")

    try:
        # 连接 PostgreSQL 数据库
        conn = psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)
        cursor = conn.cursor()

        # 严格匹配查询你 users 表中的用户
        query = "SELECT user_id, username, password, role_type, status FROM users WHERE username = %s"
        cursor.execute(query, (req.username,))
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")

        if user["status"] != "active":
            raise HTTPException(status_code=403, detail="该账户已被冻结或禁用")

        # 🔒 密码校验
        # 注意：这里采用的是直接比对。如果你的主系统数据库里存的是加密哈希（如 bcrypt），
        # 请在这里使用 passlib.hash.bcrypt.verify(req.password, user["password"])
        if user["password"] != req.password:
            raise HTTPException(status_code=401, detail="密码错误")

        # 登录成功，返回用户信息及一个临时的独立 Token
        return {
            "code": 200,
            "message": "登录成功",
            "data": {
                "userId": user["user_id"],
                "username": user["username"],
                "roleType": user["role_type"],
                "token": f"mock_token_for_user_{user['user_id']}"
            }
        }

    except HTTPException as he:
        raise he
    except Exception as e:
        print(f"数据库查询失败: {e}")
        raise HTTPException(status_code=500, detail="服务器内部数据库错误")

@router.post("/auth/register")
async def register(user: UserSchema):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # 检查用户是否存在
        cursor.execute("SELECT username FROM users WHERE username = %s", (user.username,))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="该用户已存在")
            
        # 插入新用户 (注意：这里直接存了明文，生产环境请用 bcrypt 加密)
        cursor.execute(
            "INSERT INTO users (username, password, role_type, status) VALUES (%s, %s, %s, %s)",
            (user.username, user.password, "candidate", "active")
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"code": 200, "message": "注册成功，请登录"}
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/auth/sso")
async def sso_auth(req: SSOTokenRequest):
    """SSO单点登录验证接口 - 兼容主项目的自定义令牌格式"""
    if not req.token:
        raise HTTPException(status_code=400, detail="缺少认证令牌")

    # 调试日志：打印接收到的token
    print(f"[SSO DEBUG] Received token: {req.token[:50]}...")
    print(f"[SSO DEBUG] JWT_SECRET: {JWT_SECRET}")
    
    try:
        # 解析主项目的自定义令牌格式 (base64url_payload.base64url_signature)
        payload = _verify_access_token(req.token)
        
        if not payload:
            print("[SSO ERROR] Token verification failed")
            raise HTTPException(status_code=401, detail="无效或已过期的令牌")
        
        print(f"[SSO DEBUG] Token verified successfully, payload: {payload}")
        
        # 从payload中获取用户信息（兼容uid和user_id两种键名）
        user_id = payload.get("uid") or payload.get("user_id")
        username = payload.get("username")
        
        if not user_id or not username:
            print(f"[SSO ERROR] Missing user info in payload. uid={user_id}, username={username}")
            raise HTTPException(status_code=401, detail="令牌中缺少用户信息")
        
        # 连接数据库验证用户是否存在
        conn = psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)
        cursor = conn.cursor()
        
        # 查询用户
        query = "SELECT user_id, username, role_type, status FROM users WHERE username = %s"
        cursor.execute(query, (username,))
        user = cursor.fetchone()
        
        if not user:
            # 如果用户不存在，自动创建
            cursor.execute(
                "INSERT INTO users (username, password, role_type, status) VALUES (%s, %s, %s, %s) RETURNING user_id, username, role_type, status",
                (username, f"sso_user_{user_id}", "candidate", "active")
            )
            user = cursor.fetchone()
            conn.commit()
        else:
            # 更新用户状态为活跃
            cursor.execute(
                "UPDATE users SET status = 'active' WHERE username = %s",
                (username,)
            )
            conn.commit()
        
        cursor.close()
        conn.close()
        
        # 返回用户信息
        return {
            "code": 200,
            "message": "SSO认证成功",
            "user": {
                "userId": user["user_id"],
                "username": user["username"],
                "roleType": user["role_type"],
                "status": user["status"]
            }
        }
    
    except HTTPException as he:
        raise he
    except Exception as e:
        print(f"SSO认证错误: {e}")
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")


def _base64url_decode(value: str) -> bytes:
    """Base64URL解码"""
    padding = "=" * ((4 - len(value) % 4) % 4)
    return base64.urlsafe_b64decode((value + padding).encode("ascii"))


def _verify_access_token(token: str) -> dict | None:
    """验证主项目的自定义访问令牌"""
    try:
        encoded_payload, encoded_signature = token.split(".", maxsplit=1)
        print(f"[TOKEN DEBUG] Payload part: {encoded_payload[:50]}...")
        print(f"[TOKEN DEBUG] Signature part: {encoded_signature[:50]}...")
    except ValueError:
        print("[TOKEN ERROR] Invalid token format (missing dot separator)")
        return None

    # 重新计算签名进行验证
    expected_signature = hmac.new(
        JWT_SECRET.encode("utf-8"),
        encoded_payload.encode("utf-8"),
        hashlib.sha256,
    ).digest()
    
    try:
        provided_signature = _base64url_decode(encoded_signature)
    except (ValueError, TypeError):
        print("[TOKEN ERROR] Failed to decode signature")
        return None
    
    if not hmac.compare_digest(expected_signature, provided_signature):
        print("[TOKEN ERROR] Signature mismatch")
        print(f"  Expected: {expected_signature.hex()[:50]}")
        print(f"  Provided: {provided_signature.hex()[:50]}")
        return None

    try:
        payload_bytes = _base64url_decode(encoded_payload)
        payload_str = payload_bytes.decode("utf-8")
        payload = json.loads(payload_str)
        print(f"[TOKEN DEBUG] Decoded payload: {payload}")
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"[TOKEN ERROR] Failed to decode payload: {e}")
        return None
    
    if not isinstance(payload, dict):
        print("[TOKEN ERROR] Payload is not a dictionary")
        return None

    # 检查过期时间
    expires_at = payload.get("exp")
    if not isinstance(expires_at, int):
        print("[TOKEN ERROR] Missing or invalid expiration time")
        return None
    if expires_at < int(time.time()):
        print(f"[TOKEN ERROR] Token expired: {expires_at} < {int(time.time())}")
        return None

    print("[TOKEN DEBUG] Token verification successful")
    return payload
