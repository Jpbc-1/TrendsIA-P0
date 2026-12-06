"""Carregamento e validação das configurações da aplicação."""

from dataclasses import dataclass
import os
from dotenv import load_dotenv

from src.exceptions import ConfigurationError

DEFAULT_MODEL = "gemini-2.5-flash-lite"
PLACEHOLDER_KEYS = {
    "",
    "sua_chave_aqui",
    "sua_chave_real_aqui",
    "your_api_key_here",
}


@dataclass(frozen=True)
class Settings:
    """Configurações necessárias para execução do ResumoSmart."""

    api_key: str
    model: str = DEFAULT_MODEL


def load_settings(env_path: str | None = None) -> Settings:
    """Carrega variáveis de ambiente e valida a presença da chave da API."""
    load_dotenv(dotenv_path=env_path)

    raw_key = os.getenv("GEMINI_API_KEY", "").strip()
    if raw_key.lower() in PLACEHOLDER_KEYS:
        raise ConfigurationError(
            "Credencial GEMINI_API_KEY ausente ou não configurada. "
            "Copie o arquivo .env.example para .env e informe uma chave válida."
        )

    model = os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL
    return Settings(api_key=raw_key, model=model)
