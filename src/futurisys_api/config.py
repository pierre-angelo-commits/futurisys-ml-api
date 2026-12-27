"""Configuration lue depuis les variables d'environnement ou le fichier .env."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: Literal["dev", "test", "prod"] = "dev"
    model_path: Path = Path("models/model.joblib")
    # Clé attendue dans l'en-tête X-API-Key.
    api_key: SecretStr = Field(min_length=16)
    # Compte applicatif, aux droits limités : utilisé par l'API.
    database_url: SecretStr
    # Compte administrateur : utilisé seulement par scripts/create_db.py.
    admin_database_url: SecretStr | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
