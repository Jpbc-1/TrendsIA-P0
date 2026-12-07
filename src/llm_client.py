"""Cliente de integração com a API do Google Gemini."""

import time
from typing import Any
from google import genai
from google.genai import errors, types

from src.config import Settings
from src.exceptions import AuthenticationError, LLMCommunicationError
from src.logger import get_logger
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
    """Encapsula chamadas ao SDK google-genai com parâmetros configuráveis e logs."""

    def __init__(self, settings: Settings, client: Any | None = None) -> None:
        self._settings = settings
        self._client = client or genai.Client(api_key=settings.api_key)
        self._logger = get_logger()

    def generate_summary(self, prompt: str) -> str:
        """Envia o prompt ao Gemini, registra métricas e valida a resposta."""
        timeout_ms = int(self._settings.timeout_seconds * 1000)
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            max_output_tokens=self._settings.max_tokens,
            temperature=self._settings.temperature,
            http_options=types.HttpOptions(timeout=timeout_ms),
        )

        self._logger.info(
            "etapa=chamada_llm status=iniciado model=%s max_tokens=%d temperature=%.2f timeout_ms=%d",
            self._settings.model,
            self._settings.max_tokens,
            self._settings.temperature,
            timeout_ms,
        )
        started_at = time.perf_counter()

        try:
            response = self._client.models.generate_content(
                model=self._settings.model,
                contents=prompt,
                config=config,
            )
        except errors.APIError as exc:
            elapsed_ms = (time.perf_counter() - started_at) * 1000
            status_code = getattr(exc, "code", None)
            if _is_auth_error(exc, status_code):
                self._logger.error(
                    "etapa=chamada_llm status=erro_autenticacao elapsed_ms=%.1f http_code=%s",
                    elapsed_ms,
                    status_code,
                )
                raise AuthenticationError(
                    "Falha de autenticação na API do Gemini. "
                    "Verifique se a chave informada em GEMINI_API_KEY é válida e tem permissão de uso."
                ) from exc
            self._logger.error(
                "etapa=chamada_llm status=erro_api elapsed_ms=%.1f http_code=%s",
                elapsed_ms,
                status_code,
            )
            raise LLMCommunicationError(
                "A API do Gemini está indisponível ou retornou um erro no momento. "
                "Aguarde alguns instantes e tente novamente."
            ) from exc
        except (TimeoutError, ConnectionError, OSError) as exc:
            elapsed_ms = (time.perf_counter() - started_at) * 1000
            self._logger.error(
                "etapa=chamada_llm status=erro_rede_timeout elapsed_ms=%.1f error_type=%s",
                elapsed_ms,
                type(exc).__name__,
            )
            raise LLMCommunicationError(
                "Não foi possível conectar à API do Gemini (falha de rede ou tempo limite excedido). "
                "Verifique sua conexão com a internet e tente novamente."
            ) from exc
        except Exception as exc:
            elapsed_ms = (time.perf_counter() - started_at) * 1000
            if _is_auth_error(exc):
                self._logger.error(
                    "etapa=chamada_llm status=erro_autenticacao elapsed_ms=%.1f",
                    elapsed_ms,
                )
                raise AuthenticationError(
                    "Falha de autenticação na API do Gemini. "
                    "Verifique sua chave em GEMINI_API_KEY."
                ) from exc
            self._logger.error(
                "etapa=chamada_llm status=erro_inesperado elapsed_ms=%.1f error_type=%s",
                elapsed_ms,
                type(exc).__name__,
            )
            raise LLMCommunicationError(
                "Ocorreu uma falha inesperada na comunicação com o serviço de IA. "
                "Tente novamente mais tarde."
            ) from exc

        elapsed_ms = (time.perf_counter() - started_at) * 1000
        raw_text = getattr(response, "text", None)
        validated = validate_response(raw_text)
        self._logger.info(
            "etapa=chamada_llm status=sucesso elapsed_ms=%.1f output_chars=%d",
            elapsed_ms,
            len(validated),
        )
        return validated
