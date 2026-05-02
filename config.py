import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # 模型配置 - 使用本地模型或API
    USE_LOCAL_MODEL = os.getenv("USE_LOCAL_MODEL", "false").lower() == "true"
    MODEL_PATH = os.getenv("MODEL_PATH", "models/qwen-7b-chat-q4_0.gguf")
    MODEL_TYPE = os.getenv("MODEL_TYPE", "qwen")

    # API配置
    API_BASE_URL = os.getenv("API_BASE_URL", "https://api.openai.com/v1")
    API_KEY = os.getenv("API_KEY", "")
    API_MODEL = os.getenv("API_MODEL", "gpt-4o-mini")
    API_TYPE = os.getenv("API_TYPE", "openai")

    # 向量数据库配置
    VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", "./chroma_db")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

    # LLM 参数
    MAX_CONTEXT_WINDOW = int(os.getenv("MAX_CONTEXT_WINDOW", 8192))
    MAX_NEW_TOKENS = int(os.getenv("MAX_NEW_TOKENS", 4096))
    TEMPERATURE = float(os.getenv("TEMPERATURE", 0.1))
    API_TIMEOUT = int(os.getenv("API_TIMEOUT", "120"))

    # 互联网搜索配置
    ENABLE_WEB_SEARCH = os.getenv("ENABLE_WEB_SEARCH", "true").lower() == "true"
    SEARCH_ENGINE = os.getenv("SEARCH_ENGINE", "bing")
    SEARCH_RESULTS_COUNT = int(os.getenv("SEARCH_RESULTS_COUNT", 5))

    # 文献下载配置
    LITERATURE_SAVE_DIR = os.getenv("LITERATURE_SAVE_DIR", "./literature")

    @staticmethod
    def ensure_directories():
        os.makedirs("documents", exist_ok=True)
        os.makedirs(Config.VECTOR_DB_PATH, exist_ok=True)
        os.makedirs(Config.LITERATURE_SAVE_DIR, exist_ok=True)
