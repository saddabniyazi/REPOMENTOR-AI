"""
Application configuration.

All runtime configuration is centralized here and loaded from environment
variables (via a `.env` file in local development). Using pydantic-settings
gives us validation + type safety instead of scattering `os.getenv()` calls
across the codebase.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- Google Gemini ---
    google_api_key: str
    chat_model: str = "gemini-2.5-flash"
    embedding_model: str = "models/gemini-embedding-001"
    # --- Storage ---
    upload_dir: str = "uploads"
    chroma_persist_dir: str = "chroma_store"
    sqlite_db_path: str = "repomentor.db"

    # --- Chunking / retrieval ---
    chunk_size: int = 1200
    chunk_overlap: int = 200
    retrieval_top_k: int = 6

    # --- Server ---
    frontend_origin: str = "http://localhost:3000"
    max_upload_mb: int = 500

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance so the .env file is parsed only once."""
    return Settings()