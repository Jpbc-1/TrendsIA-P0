"""Cliente de integração com a API do Google Gemini."""

from typing import Any
from google import genai
from google.genai import errors, types

from src.config import Settings
from src.exceptions import AuthenticationError, LLMCommunicationError
from src.processor import SYSTEM_INSTRUCTION, validate_response

_AUTH_ERROR_MARKERS = (
    "API_KEY_INVALID",
    "PERMISSION_DENIED",
    "UNAUTHENTICATED",
    "API KEY NOT VALID",
)


def _is_auth_error(exc: Exception, status_code: int | None = None) -> bool:
    """Identifica se a exceção representa falha de autenticação ou permissão."""
    if status_code in (401, 403):
        return True
    message = str(exc).upper()
    return any(marker in message for marker in _AUTH_ERROR_MARKERS)


class GeminiClient:
    """Encapsula chamadas ao SDK google-genai com tratamento de falhas."""

    def __init__(self, settings: Settings, client: Any | None = None) -> None:
        self._settings = settings
        self._client = client or genai.Client(api_key=settings.api_key)

    def generate_summary(self, prompt: str) -> str:
        """Envia o prompt ao Gemini e retorna o texto validado da resposta."""
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
        )
        try:
            response = self._client.models.generate_content(
                model=self._settings.model,
                contents=prompt,
                config=config,
            )
        except errors.APIError as exc:
            status_code = getattr(exc, "code", None)
            if _is_auth_error(exc, status_code):
                raise AuthenticationError(
                    "Falha de autenticação na API do Gemini. "
                    "Verifique se a chave informada em GEMINI_API_KEY é válida e tem permissão de uso."
                ) from exc
            raise LLMCommunicationError(
                "A API do Gemini está indisponível ou retornou um erro no momento. "
                "Aguarde alguns instantes e tente novamente."
            ) from exc
        except (TimeoutError, ConnectionError, OSError) as exc:
            raise LLMCommunicationError(
                "Não foi possível conectar à API do Gemini (falha de rede ou tempo limite excedido). "
                "Verifique sua conexão com a internet e tente novamente."
            ) from exc
        except Exception as exc:
            if _is_auth_error(exc):
                raise AuthenticationError(
                    "Falha de autenticação na API do Gemini. "
                    "Verifique sua chave em GEMINI_API_KEY."
                ) from exc
            raise LLMCommunicationError(
                "Ocorreu uma falha inesperada na comunicação com o serviço de IA. "
                "Tente novamente mais tarde."
            ) from exc

        raw_text = getattr(response, "text", None)
        return validate_response(raw_text)
