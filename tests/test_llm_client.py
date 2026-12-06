"""Testes offline com mocks para o cliente Gemini."""

from unittest.mock import MagicMock
from google.genai import errors
import pytest

from src.config import Settings
from src.exceptions import AuthenticationError, LLMCommunicationError
from src.llm_client import GeminiClient


def _criar_settings() -> Settings:
    return Settings(
        api_key="chave-simulada-segura",
        model="gemini-2.5-flash-lite",
        max_tokens=512,
        temperature=0.2,
        timeout_seconds=15.0,
    )


def test_generate_summary_sucesso_repassa_parametros_configurados() -> None:
    fake_sdk = MagicMock()
    fake_sdk.models.generate_content.return_value = MagicMock(
        text="## 1. Conceitos-chave\n- Normalização\n"
    )
    client = GeminiClient(settings=_criar_settings(), client=fake_sdk)

    resultado = client.generate_summary("prompt de teste")

    assert "## 1. Conceitos-chave" in resultado
    fake_sdk.models.generate_content.assert_called_once()
    kwargs = fake_sdk.models.generate_content.call_args.kwargs
    assert kwargs["model"] == "gemini-2.5-flash-lite"
    assert kwargs["contents"] == "prompt de teste"
    assert kwargs["config"].max_output_tokens == 512
    assert kwargs["config"].temperature == 0.2
    assert kwargs["config"].http_options.timeout == 15000


@pytest.mark.parametrize(
    "status_code,payload",
    [
        (400, {"error": {"status": "INVALID_ARGUMENT", "message": "API_KEY_INVALID"}}),
        (403, {"error": {"status": "PERMISSION_DENIED", "message": "Permission denied"}}),
    ],
)
def test_generate_summary_trata_credencial_invalida(
    status_code: int, payload: dict
) -> None:
    fake_sdk = MagicMock()
    fake_sdk.models.generate_content.side_effect = errors.APIError(status_code, payload)
    client = GeminiClient(settings=_criar_settings(), client=fake_sdk)

    with pytest.raises(AuthenticationError):
        client.generate_summary("prompt de teste")


@pytest.mark.parametrize(
    "erro_simulado",
    [
        TimeoutError("tempo limite excedido"),
        ConnectionError("sem rede"),
        errors.APIError(503, {"error": {"status": "UNAVAILABLE", "message": "Service unavailable"}}),
    ],
)
def test_generate_summary_trata_falha_comunicacao_e_timeout(
    erro_simulado: Exception,
) -> None:
    fake_sdk = MagicMock()
    fake_sdk.models.generate_content.side_effect = erro_simulado
    client = GeminiClient(settings=_criar_settings(), client=fake_sdk)

    with pytest.raises(LLMCommunicationError):
        client.generate_summary("prompt de teste")


@pytest.mark.parametrize("texto_retorno", [None, "", "   \n  "])
def test_generate_summary_rejeita_resposta_vazia(texto_retorno: str | None) -> None:
    fake_sdk = MagicMock()
    fake_sdk.models.generate_content.return_value = MagicMock(text=texto_retorno)
    client = GeminiClient(settings=_criar_settings(), client=fake_sdk)

    with pytest.raises(LLMCommunicationError):
        client.generate_summary("prompt de teste")
