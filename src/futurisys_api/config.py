"""Configuration lue depuis les variables d'environnement ou le fichier .env."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: Literal["dev", "test", "prod"] = "dev"
    database_url: SecretStr | None = None
    model_path: Path = Path("models/model.joblib")


@lru_cache
def get_settings() -> Settings:
    return Settings()
