import os
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()

class Settings:
    # 读取配置，如果读不到会返回 None
    ALIYUN_AK = os.getenv("ALIYUN_ACCESS_KEY_ID")
    ALIYUN_SK = os.getenv("ALIYUN_ACCESS_KEY_SECRET")
    AVATAR_APP_ID = os.getenv("ALIYUN_AVATAR_APP_ID")
    DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY")

# 实例化一个单例供全局使用
settings = Settings()