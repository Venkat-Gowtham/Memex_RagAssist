from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # App
    APP_NAME: str = "MySecondBrain"
    APP_VERSION: str = "1.0.0"
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    # AI Provider
    LLM_PROVIDER: str = "groq"          # "openai" | "groq"
    LLM_MODEL: str = "llama-3.3-70b-versatile"
    OPENAI_API_KEY: str = ""
    GROQ_API_KEY: str = ""

    # Embeddings
    EMBEDDING_PROVIDER: str = "local"   # "openai" | "local"

    # Vector Store
    CHROMA_DB_PATH: str = "./chroma_db"
    CHROMA_COLLECTION: str = "mysecond_brain"

    # Web Search
    TAVILY_API_KEY: str = ""

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
