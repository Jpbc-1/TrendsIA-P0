"""Testes unitários para validação de entrada, prompt e formatação."""

import pytest

from src.exceptions import LLMCommunicationError, ValidationError
from src.processor import build_prompt, format_output, validate_notes, validate_response


def test_validate_notes_aceita_texto_valido_e_remove_espacos() -> None:
    resultado = validate_notes("   redes de computadores: TCP garante entrega   ")
    assert resultado == "redes de computadores: TCP garante entrega"


@pytest.mark.parametrize("entrada", ["", "   ", "\n\t  ", None])
def test_validate_notes_rejeita_entrada_vazia(entrada: str | None) -> None:
    with pytest.raises(ValidationError):
        validate_notes(entrada)


def test_build_prompt_inclui_secoes_obrigatorias_e_anotacoes() -> None:
    prompt = build_prompt("Algoritmo Dijkstra encontra menor caminho em grafos sem peso negativo.")
    assert "Conceitos-chave" in prompt
    assert "Explicações simplificadas" in prompt
    assert "Perguntas de revisão" in prompt
    assert "Algoritmo Dijkstra" in prompt


@pytest.mark.parametrize("resposta", ["", "   ", None])
def test_validate_response_rejeita_resposta_vazia(resposta: str | None) -> None:
    with pytest.raises(LLMCommunicationError):
        validate_response(resposta)


def test_format_output_inclui_cabecalho_e_conteudo() -> None:
    saida = format_output("## 1. Conceitos-chave\n- Grafos")
    assert "RESUMO ACADÊMICO ESTRUTURADO" in saida
    assert "## 1. Conceitos-chave" in saida
