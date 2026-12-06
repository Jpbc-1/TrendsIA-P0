"""Ponto de entrada CLI e orquestrador do ResumoSmart."""

import sys
from typing import Callable

from src.config import load_settings
from src.exceptions import ResumoSmartError
from src.llm_client import GeminiClient
from src.processor import build_prompt, format_output, validate_notes, validate_response


def capture_notes(input_fn: Callable[[str], str] = input) -> str:
    """Captura as anotações brutas informadas pelo usuário no terminal."""
    print("=== ResumoSmart — Organizador Inteligente de Notas de Estudo ===")
    try:
        raw_notes = input_fn("Cole suas anotações de estudo e pressione Enter:\n> ")
    except EOFError:
        raw_notes = ""
    return validate_notes(raw_notes)


def run_cli(input_fn: Callable[[str], str] = input) -> int:
    """Executa o fluxo completo da aplicação CLI com tratamento amigável de erros."""
    try:
        # 1. Captura e validação da entrada
        notes = capture_notes(input_fn=input_fn)

        # 2. Carregamento da configuração
        settings = load_settings()

        # 3. Preparação do prompt/solicitação
        prompt = build_prompt(notes)

        # 4. Chamada ao modelo
        print("\nProcessando anotações com o Gemini...")
        client = GeminiClient(settings=settings)
        raw_response = client.generate_summary(prompt)

        # 5. Tratamento/validação da resposta
        validated_summary = validate_response(raw_response)

        # 6. Apresentação do resultado
        print(format_output(validated_summary))
        return 0
    except ResumoSmartError as exc:
        print(f"\n[Aviso] {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\n[Aviso] Execução cancelada pelo usuário.", file=sys.stderr)
        return 130
    except Exception:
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
