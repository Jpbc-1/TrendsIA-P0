"""Carregamento e validação das configurações e parâmetros do LLM."""

from dataclasses import dataclass
import os
from dotenv import load_dotenv

from src.exceptions import ConfigurationError

DEFAULT_MODEL = "gemini-3.1-flash-lite"
DEFAULT_MAX_TOKENS = 1024
DEFAULT_TEMPERATURE = 0.3
DEFAULT_TIMEOUT_SECONDS = 30.0
PLACEHOLDER_KEYS = {
    "",
    "sua_chave_aqui",
    "sua_chave_real_aqui",
    "your_api_key_here",
}


def _parse_positive_int(env_name: str, default: int) -> int:
    """Lê e valida um inteiro positivo de variável de ambiente."""
    raw = os.getenv(env_name, "").strip()
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError as exc:
        raise ConfigurationError(
            f"Parâmetro {env_name} inválido ('{raw}'). Informe um número inteiro positivo."
        ) from exc
    if value <= 0:
        raise ConfigurationError(
            f"Parâmetro {env_name} deve ser maior que zero (recebido: {value})."
        )
    return value


def _parse_float_range(
    env_name: str,
    default: float,
    min_val: float,
    max_val: float,
    inclusive_min: bool = True,
) -> float:
    """Lê e valida um número decimal dentro de um intervalo permitido."""
    raw = os.getenv(env_name, "").strip()
    if not raw:
        return default
    try:
        value = float(raw)
    except ValueError as exc:
        raise ConfigurationError(
            f"Parâmetro {env_name} inválido ('{raw}'). Informe um valor numérico."
        ) from exc

    below_min = value < min_val if inclusive_min else value <= min_val
    if below_min or value > max_val:
        raise ConfigurationError(
            f"Parâmetro {env_name} fora do intervalo permitido ({min_val} a {max_val})."
        )
    return value


@dataclass(frozen=True)
class Settings:
    """Configurações de credencial e geração para o ResumoSmart."""

    api_key: str
    model: str = DEFAULT_MODEL
    max_tokens: int = DEFAULT_MAX_TOKENS
    temperature: float = DEFAULT_TEMPERATURE
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS


def load_settings(env_path: str | None = None) -> Settings:
    """Carrega variáveis de ambiente e valida credencial e hiperparâmetros."""
    load_dotenv(dotenv_path=env_path)

    raw_key = os.getenv("GEMINI_API_KEY", "").strip()
    if raw_key.lower() in PLACEHOLDER_KEYS:
        raise ConfigurationError(
            "Credencial GEMINI_API_KEY ausente ou não configurada. "
            "Copie o arquivo .env.example para .env e informe uma chave válida."
        )

    model = os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL
    max_tokens = _parse_positive_int("GEMINI_MAX_TOKENS", DEFAULT_MAX_TOKENS)
    temperature = _parse_float_range("GEMINI_TEMPERATURE", DEFAULT_TEMPERATURE, 0.0, 2.0)
    timeout_seconds = _parse_float_range(
        "GEMINI_TIMEOUT_SECONDS",
        DEFAULT_TIMEOUT_SECONDS,
        0.0,
        300.0,
        inclusive_min=False,
    )

    return Settings(
        api_key=raw_key,
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
        timeout_seconds=timeout_seconds,
    )
