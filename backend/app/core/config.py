"""
Centralized application configuration.
All values are overridable via environment variables or a .env file,
so the same image runs unmodified across local, staging, and AWS.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- App ---
    APP_NAME: str = "AI Research Assistant"
    ENV: str = "development"
    DEBUG: bool = True

    # --- Security ---
    SECRET_KEY: str = "change-me-in-production-use-a-long-random-string"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24h

    # --- Database ---
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/research_assistant"

    # --- Vector store ---
    CHROMA_PERSIST_DIR: str = "./chroma_data"
    CHROMA_COLLECTION: str = "research_documents"

    # --- Embeddings ---
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"  # sentence-transformers model

    # --- LLM providers ---
    LLM_PROVIDER: str = "openai"  # "openai" | "gemini"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-flash"

    # --- Web search ---
    WEB_SEARCH_MAX_RESULTS: int = 5

    # --- RAG ---
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 150
    TOP_K_VECTOR: int = 8
    TOP_K_BM25: int = 8
    TOP_K_FINAL: int = 6
    HYBRID_ALPHA: float = 0.6  # weight toward vector score vs bm25 score

    # --- CORS ---
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # --- File uploads ---
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_MB: int = 25


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
