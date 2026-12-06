import os
from dotenv import load_dotenv
from google import genai


def main() -> None:
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")

    if not api_key:
        print("Erro: variável de ambiente GEMINI_API_KEY não configurada.")
        return

    print("=== ResumoSmart (Básico) ===")
    notas = input("Cole suas anotações de estudo: ")

    prompt = (
        "Você é um assistente acadêmico. Transforme as anotações de estudo abaixo "
        "em um resumo estruturado em português contendo:\n"
        "1. Conceitos-chave\n"
        "2. Explicações simplificadas\n"
        "3. Perguntas de revisão\n\n"
        f"Anotações:\n{notas}"
    )

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
    )

    print("\n--- Resumo Estruturado ---")
    print(response.text)


if __name__ == "__main__":
    main()
