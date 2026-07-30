"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"


class Settings(BaseSettings):
    """Strongly typed application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str = Field(default="", description="OpenAI API key")
    openai_model: str = Field(
        default="gpt-4o-mini",
        description="OpenAI model for query planning and formatting",
    )
    data_dir: Path = Field(default=DATA_DIR)
    log_level: str = Field(default="INFO")
    default_result_limit: int = Field(default=20, ge=1, le=100)
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
