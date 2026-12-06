"""Testes unitários para carregamento e validação de configurações (.env)."""

from pathlib import Path
import pytest

from src.config import (
    DEFAULT_MAX_TOKENS,
    DEFAULT_MODEL,
    DEFAULT_TEMPERATURE,
    DEFAULT_TIMEOUT_SECONDS,
    load_settings,
)
from src.exceptions import ConfigurationError


def _limpar_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in (
        "GEMINI_API_KEY",
        "GEMINI_MODEL",
        "GEMINI_MAX_TOKENS",
        "GEMINI_TEMPERATURE",
        "GEMINI_TIMEOUT_SECONDS",
    ):
        monkeypatch.delenv(var, raising=False)


def test_load_settings_carrega_padroes_com_chave_valida(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _limpar_env(monkeypatch)
    env_file = tmp_path / ".env"
    env_file.write_text("GEMINI_API_KEY=chave-teste-valida-123\n", encoding="utf-8")

    settings = load_settings(env_path=str(env_file))

    assert settings.api_key == "chave-teste-valida-123"
    assert settings.model == DEFAULT_MODEL
    assert settings.max_tokens == DEFAULT_MAX_TOKENS
    assert settings.temperature == DEFAULT_TEMPERATURE
    assert settings.timeout_seconds == DEFAULT_TIMEOUT_SECONDS


def test_load_settings_aplica_parametros_customizados_do_env(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _limpar_env(monkeypatch)
    env_file = tmp_path / ".env"
    env_file.write_text(
        "GEMINI_API_KEY=chave-custom-456\n"
        "GEMINI_MODEL=gemini-2.5-flash\n"
        "GEMINI_MAX_TOKENS=2048\n"
        "GEMINI_TEMPERATURE=0.7\n"
        "GEMINI_TIMEOUT_SECONDS=45\n",
        encoding="utf-8",
    )

    settings = load_settings(env_path=str(env_file))

    assert settings.model == "gemini-2.5-flash"
    assert settings.max_tokens == 2048
    assert settings.temperature == 0.7
    assert settings.timeout_seconds == 45.0


@pytest.mark.parametrize("chave", ["", "   ", "sua_chave_aqui", "sua_chave_real_aqui"])
def test_load_settings_falha_quando_credencial_ausente_ou_placeholder(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, chave: str
) -> None:
    _limpar_env(monkeypatch)
    monkeypatch.setattr("src.config.load_dotenv", lambda **_: False)
    if chave:
        monkeypatch.setenv("GEMINI_API_KEY", chave)

    with pytest.raises(ConfigurationError):
        load_settings(env_path=str(tmp_path / "inexistente.env"))


@pytest.mark.parametrize("valor", ["abc", "0", "-50"])
def test_load_settings_falha_com_max_tokens_invalido(
    monkeypatch: pytest.MonkeyPatch, valor: str
) -> None:
    _limpar_env(monkeypatch)
    monkeypatch.setattr("src.config.load_dotenv", lambda **_: False)
    monkeypatch.setenv("GEMINI_API_KEY", "chave-valida")
    monkeypatch.setenv("GEMINI_MAX_TOKENS", valor)

    with pytest.raises(ConfigurationError):
        load_settings()


@pytest.mark.parametrize("valor", ["quente", "-0.1", "2.5"])
def test_load_settings_falha_com_temperature_invalida(
    monkeypatch: pytest.MonkeyPatch, valor: str
) -> None:
    _limpar_env(monkeypatch)
    monkeypatch.setattr("src.config.load_dotenv", lambda **_: False)
    monkeypatch.setenv("GEMINI_API_KEY", "chave-valida")
    monkeypatch.setenv("GEMINI_TEMPERATURE", valor)

    with pytest.raises(ConfigurationError):
        load_settings()
