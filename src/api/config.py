"""Application configuration using Pydantic Settings for type-safe environment variables."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    Attributes:
        openai_api_key: OpenAI API key (required)
        database_url: SQLite database file path (default: sqlite:///./data/queries.db)
        cors_origins: Allowed CORS origins for Streamlit frontend (default: http://localhost:8501)
    """

    openai_api_key: str
    database_url: str = "sqlite:///./data/queries.db"
    cors_origins: list[str] = ["http://localhost:8501"]

    model_config = SettingsConfigDict(env_file=".env")


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance.

    Using @lru_cache ensures settings are loaded once and reused across requests.
    Supports dependency injection and can be overridden in tests.

    Returns:
        Settings: Application settings instance
    """
    return Settings()
