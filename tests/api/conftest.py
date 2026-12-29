# 测试配置文件
import os
from pathlib import Path

# API基础URL
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8080/api")

# 测试账号配置
TEST_ACCOUNTS = {
    "jobseeker": {
        "username": os.getenv("JOBSEEKER_USERNAME", "test_user"),
        "password": os.getenv("JOBSEEKER_PASSWORD", "Test@123"),
    },
    "hr": {
        "username": os.getenv("HR_USERNAME", "hr_user"),
        "password": os.getenv("HR_PASSWORD", "Test@123"),
    },
    "admin": {
        "username": os.getenv("ADMIN_USERNAME", "admin_user"),
        "password": os.getenv("ADMIN_PASSWORD", "Admin@123"),
    },
}

# 超时设置
REQUEST_TIMEOUT = 10  # 秒

# 测试报告输出目录
REPORT_DIR = Path(__file__).parent / "reports"
REPORT_DIR.mkdir(exist_ok=True)
