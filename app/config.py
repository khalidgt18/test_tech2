from functools import lru_cache

from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    model_config = ConfigDict(env_file=".env")

    app_name: str = "Anomalie Adresse API"
    app_version: str = "1.0.0"
    database_url: str = "sqlite:///./anomalies.db"
    debug: bool = False


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
