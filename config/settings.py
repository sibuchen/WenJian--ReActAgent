import os
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

class SibuchenSettings:
    # LLM 配置
    LLM_BASE_URL = os.getenv('LLM_BASE_URL')
    LLM_MODEL_ID = os.getenv('LLM_MODEL_ID')
    LLM_API_KEY = os.getenv('LLM_API_KEY')
    LLM_TIMEOUT = int(os.getenv('LLM_TIMEOUT',"60"))

    # 工具 配置
    SERPAPI_API_KEY = os.getenv('SERPAPI_API_KEY')

    @classmethod
    def validate(cls):
        # 配置检查
        if not cls.LLM_BASE_URL:
            raise ValueError("LLM_BASE_URL is not set,please check your .env file")
        if not cls.LLM_MODEL_ID:
            raise ValueError("LLM_MODEL_ID is not set,please check your .env file")
        if not cls.LLM_API_KEY:
            raise ValueError("LLM_API_KEY is not set,please check your .env file")
        if not cls.SERPAPI_API_KEY:
            raise ValueError("SERPAPI_API_KEY is not set,please check your .env file")
        print("Configuration loaded successfully")

# 实例化配置对象
settings = SibuchenSettings()
