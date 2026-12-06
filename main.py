"""Ponto de entrada CLI e orquestrador do ResumoSmart."""

from pathlib import Path
import sys
import time
from typing import Callable

from src.config import load_settings
from src.exceptions import ResumoSmartError
from src.llm_client import GeminiClient
from src.logger import DEFAULT_LOG_PATH, configure_logging
from src.processor import build_prompt, format_output, validate_notes, validate_response


def capture_notes(input_fn: Callable[[str], str] = input) -> str:
    """Captura as anotações brutas informadas pelo usuário no terminal."""
    print("=== ResumoSmart — Organizador Inteligente de Notas de Estudo ===")
    try:
        raw_notes = input_fn("Cole suas anotações de estudo e pressione Enter:\n> ")
    except EOFError:
        raw_notes = ""
    return validate_notes(raw_notes)


def run_cli(
    input_fn: Callable[[str], str] = input,
    log_path: Path | str = DEFAULT_LOG_PATH,
) -> int:
    """Executa o fluxo completo da aplicação CLI com logs e tratamento de erros."""
    logger = configure_logging(log_path=log_path)
    started_at = time.perf_counter()
    logger.info("etapa=execucao status=iniciado")

    try:
        # 1. Captura e validação da entrada
        notes = capture_notes(input_fn=input_fn)
        logger.info("etapa=validacao_entrada status=sucesso input_chars=%d", len(notes))

        # 2. Carregamento da configuração
        settings = load_settings()
        logger.info(
            "etapa=configuracao status=sucesso model=%s max_tokens=%d temperature=%.2f",
            settings.model,
            settings.max_tokens,
            settings.temperature,
        )

        # 3. Preparação do prompt/solicitação
        prompt = build_prompt(notes)
        logger.info("etapa=preparacao_prompt status=sucesso prompt_chars=%d", len(prompt))

        # 4. Chamada ao modelo
        print("\nProcessando anotações com o Gemini...")
        client = GeminiClient(settings=settings)
        raw_response = client.generate_summary(prompt)

        # 5. Tratamento/validação da resposta
        validated_summary = validate_response(raw_response)

        # 6. Apresentação do resultado
        print(format_output(validated_summary))
        total_ms = (time.perf_counter() - started_at) * 1000
        logger.info("etapa=execucao status=sucesso total_elapsed_ms=%.1f", total_ms)
        return 0
    except ResumoSmartError as exc:
        total_ms = (time.perf_counter() - started_at) * 1000
        logger.warning(
            "etapa=execucao status=erro_controlado error_type=%s total_elapsed_ms=%.1f",
            type(exc).__name__,
            total_ms,
        )
        print(f"\n[Aviso] {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        total_ms = (time.perf_counter() - started_at) * 1000
        logger.info("etapa=execucao status=cancelado total_elapsed_ms=%.1f", total_ms)
        print("\n[Aviso] Execução cancelada pelo usuário.", file=sys.stderr)
        return 130
    except Exception as exc:
        total_ms = (time.perf_counter() - started_at) * 1000
        logger.exception(
            "etapa=execucao status=erro_inesperado error_type=%s total_elapsed_ms=%.1f",
            type(exc).__name__,
            total_ms,
        )
        print(
            "\n[Erro] Ocorreu uma falha inesperada durante a execução. "
            "Verifique sua configuração e tente novamente.",
            file=sys.stderr,
        )
        return 1


def main() -> None:
    """Ponto de entrada principal da linha de comando."""
    raise SystemExit(run_cli())


if __name__ == "__main__":
    main()
