
from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


# Localização da raiz do projeto
PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """
    Configurações gerais da aplicação.
    Os valores são carregados do arquivo .env.
    """

    gemini_api_key: SecretStr
    gemini_model: str = "gemini-3.5-flash-lite"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    """
    Retorna as configurações da aplicação.

    O cache evita carregar o arquivo .env
    repetidamente durante a execução.
    """
    return Settings()
