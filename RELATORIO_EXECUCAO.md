# Relatório de Execução — ResumoSmart (P0)

## 1. Evolução por Nível

- **Nível Básico (`p0-basico`):** estrutura mínima do projeto (`main.py`, `requirements.txt`, `.env.example`, `.gitignore`) com fluxo CLI síncrono em arquivo único capaz de carregar `GEMINI_API_KEY`, ler anotações via `input()`, consultar a API do Gemini e imprimir o resumo no terminal.
- **Nível Intermediário (`p0-intermediario`):** refatoração incremental separando responsabilidades em `src/config.py`, `src/processor.py`, `src/llm_client.py`, `src/exceptions.py` e `main.py` como orquestrador em 6 etapas. Implementação de tratamento amigável (sem stack traces crus) para entrada vazia, chave ausente/placeholder, erro de autenticação (`API_KEY_INVALID` / `PERMISSION_DENIED`), timeout/rede e resposta vazia.
- **Nível Avançado (`p0-avancado`):** parametrização externa do LLM via `.env` (`GEMINI_MODEL`, `GEMINI_MAX_TOKENS`, `GEMINI_TEMPERATURE`, `GEMINI_TIMEOUT_SECONDS`) com validação de limites; registro estruturado de execução em `logs/app.log` via `src/logger.py` (etapas, duração em ms e status, sem chaves ou conteúdo das notas); suíte `pytest` 100% offline em `tests/` (35 casos) e validação em ambiente virtual limpo.

## 2. Decisões Principais

| Decisão tomada | Alternativa considerada | Justificativa |
| :--- | :--- | :--- |
| Uso do SDK oficial `google-genai` com modelo padrão `gemini-3.1-flash-lite` | Chamadas REST manuais via `requests` ou SDK legado `google-generativeai` | O SDK `google-genai` oferece tipagem Pydantic (`GenerateContentConfig`, `HttpOptions`), exceções estruturadas (`APIError`) e suporte ativo sem boilerplate HTTP manual. |
| Separação em módulos (`config`, `processor`, `llm_client`, `logger`, `exceptions`) | Manter toda a lógica concentrada no `main.py` | Isola regras puras (validação e prompt) da camada de I/O e rede, permitindo evoluir parâmetros e testar cada etapa de forma independente. |
| Configuração de modelo e hiperparâmetros via `.env` com `dataclass Settings` | Parâmetros fixos no código ou argumentos extensos de linha de comando | Permite ajustar modelo, temperatura, limite de tokens e timeout sem alterar código-fonte e impede execução acidental com placeholders do `.env.example`. |
| Suíte `pytest` offline com injeção de cliente mockado e `monkeypatch` | Testes dependentes de chamada real à API Gemini | Garante determinismo, custo zero, velocidade (~1,2s–1,4s) e cobertura confiável de falhas raras (timeout, 401/403, 503, resposta vazia). |

## 3. Testes e Resultados

| Teste | Entrada ou situação | Resultado esperado | Resultado obtido |
| :--- | :--- | :--- | :--- |
| Entrada válida | Texto de estudo com espaços extras em `validate_notes`, fluxo CLI simulado e execução real via terminal | Normalização do texto, geração de resumo nas 3 seções, código de saída `0` | Aprovado (`35 passed` no `pytest`; resumo formatado exibido e `exit_code == 0`) |
| Entrada vazia | String vazia `""`, espaços `"   "`, quebras `\n\t` ou `None` | Rejeição com `ValidationError` e mensagem `[Aviso]` amigável sem traceback (`exit_code == 1`) | Aprovado (validado em `test_processor.py`, `test_cli_and_logging.py` e CLI real via pipe) |
| Credencial ausente / placeholder | `GEMINI_API_KEY` ausente, vazia ou definida como `sua_chave_aqui` | Bloqueio na etapa de configuração com `ConfigurationError` orientando copiar `.env.example` | Aprovado (`test_config.py` e `test_cli_and_logging.py` com código `1` e sem traceback) |
| Credencial inválida | Simulação de `APIError` HTTP `400` (`API_KEY_INVALID`) e `403` (`PERMISSION_DENIED`) | Mapeamento para `AuthenticationError` e aviso amigável no `stderr` | Aprovado (`test_llm_client.py` e `test_cli_and_logging.py` sem stack trace) |
| Falha de comunicação / timeout | Simulação de `TimeoutError`, `ConnectionError`, `APIError` HTTP `503` e indisponibilidade real de modelo | Mapeamento para `LLMCommunicationError` com orientação de rede/disponibilidade | Aprovado (`test_llm_client.py` e `test_cli_and_logging.py`) |
| Resposta vazia do modelo | `response.text` retornando `None`, `""` ou `"   \n  "` | Rejeição via `validate_response` disparando `LLMCommunicationError` | Aprovado (`test_processor.py` e `test_llm_client.py`) |
| Execução offline sem chamada real | Suíte completa `pytest -v` (35 testes) com `MagicMock` e auditoria de `logs/app.log` | 100% dos testes aprovados offline e ausência de chave/notas nos logs | Aprovado (`35 passed in 1.22s` no `.venv` local; chave e nota ausentes do log) |
| Validação em ambiente limpo | Novo `venv` criado do zero, `pip install -r requirements.txt`, `pytest -v` e `python main.py` | Instalação limpa sem conflitos, `pytest` 100% aprovado e CLI funcional | Aprovado (`35 passed in 1.37s`; `main.py` tratou entrada vazia com `[Aviso]`) |

## 4. Falhas e Limitações

1. **Sobrecarga/indisponibilidade do modelo `gemini-2.5-flash-lite` na execução real:** durante a validação real no terminal, o modelo inicialmente configurado (`gemini-2.5-flash-lite`) retornou erro/indisponibilidade e acionou o aviso amigável da CLI. A causa foi identificada inspecionando `logs/app.log` e resolvida alterando `GEMINI_MODEL` para `gemini-3.1-flash-lite` via configuração, sem alterar o código-fonte.
2. **Descoberta de módulos ao rodar `pytest` direto:** na primeira execução de `pytest` dentro do `.venv`, os arquivos de teste falharam na coleta com `ModuleNotFoundError` por ausência da raiz do projeto no `sys.path`. Resolvido com `pytest.ini` (`pythonpath = .` e `testpaths = tests`).
3. **Unidade de timeout no SDK `google-genai`:** `types.HttpOptions.timeout` espera milissegundos, não segundos; o código converte `GEMINI_TIMEOUT_SECONDS * 1000` explicitamente para evitar timeouts prematuros.
4. **Limitação remanescente:** a leitura via `input()` é de linha única na execução interativa padrão, mantida para preservar simplicidade de CLI síncrona sem expandir o escopo do P0.

## 5. Uso de IA no Desenvolvimento

- **Ferramenta utilizada:** assistente de codificação com IA via Antigravity integrado ao workspace local.
- **Tarefas delegadas:** estruturação incremental dos módulos em `src/`, definição da hierarquia de exceções, escrita dos casos de teste offline com `pytest` e revisão da documentação (`README.md` e relatório).
- **O que foi aproveitado e ajustado:** o esqueleto modular e os mocks aceleraram a entrega, mas exigiram ajustes manuais após verificação real — remoção de `"INVALID_ARGUMENT"` genérico como marcador de autenticação, criação do `pytest.ini`, conversão do timeout para milissegundos e troca do modelo padrão após teste real.
- **Verificação realizada:** cada marco foi validado por execução em Python (incluindo chamada real à API), suíte completa `pytest -v` (35 testes offline), inspeção de `git diff`/`git log` e reprodução em ambiente virtual limpo.

## 6. Reflexão Final

- **Principal aprendizado:** construir integrações com LLMs exige tratar a API como componente não determinístico e sujeito a falhas de rede, cota, sobrecarga e formato, separando claramente regras de negócio de chamadas externas para viabilizar testes offline confiáveis.
- **Competência mais desenvolvida (C01–C04):** **C03 / C04** (arquitetura modular, tratamento robusto de erros, observabilidade segura sem vazamento de credenciais e validação automatizada com mocks).
- **Aspecto a aprimorar:** evoluir a captura de entrada no terminal para aceitar textos multilinha com delimitador explícito (ou leitura de arquivo `.txt`/`.md` via argumento CLI opcional) sem comprometer a simplicidade do fluxo.