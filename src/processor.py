"""Validação de entrada, preparação de prompt e formatação da resposta."""

from src.exceptions import LLMCommunicationError, ValidationError

SYSTEM_INSTRUCTION = (
    "Você é um assistente acadêmico especialista em síntese didática. "
    "Organize anotações de estudo em português claro, objetivo e fiel ao conteúdo enviado."
)


def validate_notes(raw_notes: str | None) -> str:
    """Valida e normaliza as anotações fornecidas pelo usuário."""
    if raw_notes is None or not raw_notes.strip():
        raise ValidationError(
            "Nenhuma anotação foi informada. Digite ou cole um texto de estudo válido."
        )
    return raw_notes.strip()


def build_prompt(notes: str) -> str:
    """Monta o prompt estruturado para geração do resumo acadêmico."""
    clean_notes = validate_notes(notes)
    return (
        "Transforme as anotações de estudo abaixo em um resumo acadêmico estruturado "
        "contendo exatamente as três seções a seguir:\n\n"
        "## 1. Conceitos-chave\n"
        "- Liste os termos e ideias centrais com definições diretas.\n\n"
        "## 2. Explicações simplificadas\n"
        "- Explique os mecanismos ou relações principais em linguagem acessível.\n\n"
        "## 3. Perguntas de revisão\n"
        "- Elabore de 3 a 5 perguntas curtas para autoavaliação.\n\n"
        f"Anotações brutas:\n{clean_notes}"
    )


def validate_response(raw_text: str | None) -> str:
    """Garante que o modelo retornou conteúdo textual utilizável."""
    if raw_text is None or not isinstance(raw_text, str) or not raw_text.strip():
        raise LLMCommunicationError(
            "O modelo retornou uma resposta vazia ou inesperada. "
            "Tente novamente com anotações mais detalhadas."
        )
    return raw_text.strip()


def format_output(summary_text: str) -> str:
    """Formata o resumo validado para exibição no terminal."""
    clean_summary = validate_response(summary_text)
    separator = "=" * 60
    return f"\n{separator}\nRESUMO ACADÊMICO ESTRUTURADO\n{separator}\n{clean_summary}\n{separator}"
