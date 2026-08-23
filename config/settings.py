from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from typing import Literal
import json


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── App ────────────────────────────────────────────────────
    APP_ENV: Literal["development", "staging", "production"] = "development"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    API_SECRET_KEY: str = "change-me"
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    # ── OpenAI ─────────────────────────────────────────────────
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o"
    OPENAI_TEMPERATURE: float = 0.0

    # ── Google Gemini ──────────────────────────────────────────
    GOOGLE_API_KEY: str = ""
    GOOGLE_MODEL: str = "gemini-2.0-flash"

    # ── LangSmith ──────────────────────────────────────────────
    LANGCHAIN_TRACING_V2: bool = False
    LANGCHAIN_API_KEY: str = ""
    LANGCHAIN_PROJECT: str = "ai-agent-dev"

    # ── Vector Store ───────────────────────────────────────────
    CHROMA_PERSIST_DIR: str = "./data/chroma_db"
    PINECONE_API_KEY: str = ""
    PINECONE_INDEX_NAME: str = "ai-agent-index"
    PINECONE_ENVIRONMENT: str = "us-east-1-aws"

    # ── Embeddings ─────────────────────────────────────────────
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_DIMENSION: int = 1536

    # ── Database ───────────────────────────────────────────────
    DATABASE_URL: str = "postgresql://user:pass@localhost:5432/ai_agent"

    # ── Memory ─────────────────────────────────────────────────
    CHECKPOINTER_BACKEND: Literal["memory", "postgres", "redis"] = "memory"
    REDIS_URL: str = "redis://localhost:6379"

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors(cls, v: str | list) -> list[str]:
        if isinstance(v, str):
            return json.loads(v)
        return v

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    @property
    def is_development(self) -> bool:
        return self.APP_ENV == "development"


# Singleton instance — import này ở mọi nơi trong project
settings = Settings()
