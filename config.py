from pydantic_settings import BaseSettings
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    LLM_API_KEY: str = "sk-your-api-key"
    LLM_BASE_URL: str = "https://api.deepseek.com/v1"
    LLM_MODEL: str = "deepseek-chat"
    # 识图解析报价单时使用的模型（若支持视觉则可与 LLM_MODEL 相同；若主模型不识图，可填视觉模型名如 qwen-vl-max）
    LLM_VISION_MODEL: str = ""

    EMBEDDING_API_KEY: str = ""
    EMBEDDING_BASE_URL: str = ""
    EMBEDDING_MODEL: str = "text-embedding-3-small"

    DB_URL: str = f"sqlite:///{BASE_DIR / 'steel_pipe.db'}"

    CHROMA_PERSIST_DIR: str = str(BASE_DIR / "chroma_db")
    KNOWLEDGE_DOCS_DIR: str = str(BASE_DIR / "knowledge" / "docs")

    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 80
    RETRIEVAL_TOP_K: int = 4

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
