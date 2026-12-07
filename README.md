# ResumoSmart — Organizador Inteligente de Notas de Estudo

## 1. Problema Escolhido
**Em uma frase:** transformar anotações brutas, apressadas e desorganizadas de aula em resumos acadêmicos estruturados para revisão rápida.

Durante aulas e leituras técnicas, estudantes costumam registrar tópicos soltos, abreviações e frases incompletas. Revisar esse material antes de provas ou pesquisas exige tempo manual significativo para identificar conceitos centrais, reescrever explicações e formular perguntas de fixação.

## 2. Público-Alvo
Estudantes universitários, pós-graduandos e pesquisadores que precisam converter notas informais de estudo em material estruturado de revisão diretamente pelo terminal.

## 3. Justificativa Técnica para Uso de LLM
Regras determinísticas, expressões regulares ou heurísticas de texto não conseguem lidar com a ambiguidade semântica, abreviações pessoais, erros de digitação e ausência de marcadores fixos presentes em anotações humanas. Um Modelo de Linguagem (LLM) compreende o contexto da disciplina, infere relações implícitas e sintetiza o conteúdo em três formatos didáticos distintos (conceitos, explicação simplificada e perguntas de revisão).

## 4. Arquitetura, Funcionamento e Limites
A aplicação segue uma arquitetura modular em Python separando responsabilidades em 6 etapas orquestradas pelo CLI:

1. **Captura e validação de entrada** (`main.py`, `src/processor.py`): lê o texto pelo terminal e bloqueia entradas vazias ou apenas com espaços.
2. **Carregamento de configuração** (`src/config.py`): lê credenciais e parâmetros do LLM via `.env`, validando placeholders e faixas permitidas.
3. **Preparação do prompt** (`src/processor.py`): combina instrução de sistema e anotações validadas no template de saída em 3 seções.
4. **Chamada ao modelo** (`src/llm_client.py`): envia a requisição ao SDK `google-genai` com modelo, `max_output_tokens`, `temperature` e timeout configurados.
5. **Validação da resposta** (`src/processor.py`): garante que o retorno textual não é nulo ou vazio.
6. **Apresentação, tratamento de erros e logs** (`main.py`, `src/exceptions.py`, `src/logger.py`): exibe o resumo formatado ou mensagens amigáveis sem stack traces crus e registra métricas operacionais (etapa, duração e status) em `logs/app.log`, **sem gravar chaves ou texto das notas**.

**Limites de escopo:** aplicação 100% CLI local, sem interface gráfica/web, sem banco de dados, sem histórico persistente e sem pipeline RAG.

## 5. Requisitos e Dependências
- **Python:** 3.10 ou superior
- **Dependências** (`requirements.txt`):
  - `google-genai` (SDK oficial da API Google Gemini)
  - `python-dotenv` (leitura do arquivo `.env`)
  - `pytest` (execução da suíte de testes automatizados offline)

## 6. Instalação, Configuração e Execução

### 6.1. Clonar o repositório
```bash
git clone https://github.com/Jpbc-1/TrendsIA-P0.git
cd TrendsIA-P0
```

### 6.2. Criar e ativar o ambiente virtual
```bash
python -m venv .venv
```
No Windows (PowerShell):
```powershell
.\.venv\Scripts\Activate.ps1
```
No Linux/macOS:
```bash
source .venv/bin/activate
```

### 6.3. Instalar as dependências
```bash
pip install -r requirements.txt
```

### 6.4. Configurar o arquivo `.env`
Copie `.env.example` para `.env` e informe sua chave da API Gemini e os parâmetros desejados (sem versionar o `.env`):
```env
GEMINI_API_KEY=sua_chave_real_aqui
GEMINI_MODEL=gemini-2.5-flash-lite
GEMINI_MAX_TOKENS=1024
GEMINI_TEMPERATURE=0.3
GEMINI_TIMEOUT_SECONDS=30
```

### 6.5. Executar a aplicação
```bash
python main.py
```

## 7. Exemplos Reais de Entrada e Saída

### Entrada no terminal
```text
=== ResumoSmart — Organizador Inteligente de Notas de Estudo ===
Cole suas anotações de estudo e pressione Enter:
> aula SO - escalonamento CPU: FIFO simples mas sofre efeito comboio; SJF otimo p/ tempo medio de espera mas precisa estimar burst; Round Robin usa quantum fixo bom p/ sistemas interativos
```

### Saída estruturada
```text
============================================================
RESUMO ACADÊMICO ESTRUTURADO
============================================================
## 1. Conceitos-chave
- **Escalonamento de CPU:** política do sistema operacional que seleciona qual processo pronto recebe o processador.
- **FIFO (First-In, First-Out):** executa os processos por ordem de chegada; sujeito ao efeito comboio.
- **SJF (Shortest Job First):** prioriza o processo com menor tempo de rajada de CPU, reduzindo o tempo médio de espera.
- **Round Robin:** alterna processos em fatias fixas de tempo (*quantum*), favorecendo sistemas interativos.

## 2. Explicações simplificadas
- No **FIFO**, um processo longo bloqueia processos curtos atrás dele (efeito comboio).
- O **SJF** atinge o menor tempo médio de espera teórico, mas exige estimar quanto tempo cada processo levará.
- O **Round Robin** garante que todos os processos avancem periodicamente ao limitar cada turno pelo *quantum*.

## 3. Perguntas de revisão
1. O que caracteriza o efeito comboio no escalonamento FIFO?
2. Por que o algoritmo SJF é difícil de aplicar exatamente na prática?
3. Como o tamanho do *quantum* influencia o desempenho do Round Robin?
============================================================
```

## 8. Testes: Reais vs. Simulados (`pytest`)
Para executar a suíte automatizada **100% offline** (sem chave real e sem consumir a API):
```bash
pytest -v
```

- **Testes simulados (offline):** validam regras de entrada, leitura de `.env` e parâmetros (`GEMINI_MODEL`, `GEMINI_MAX_TOKENS`, `GEMINI_TEMPERATURE`), montagem do prompt, auditoria de logs sem vazamento de segredos e simulação via `unittest.mock` / `monkeypatch` de resposta válida, credencial inválida (`API_KEY_INVALID` / `PERMISSION_DENIED`), timeout/rede e resposta vazia.
- **Testes reais (com API):** exigem `.env` com `GEMINI_API_KEY` válida e conexão com a internet ao rodar `python main.py`, permitindo inspecionar latência e qualidade real da resposta do modelo.

## 9. Limitações Conhecidas
- Execuções reais dependem de conexão com a internet, disponibilidade do serviço Gemini e cota da chave configurada.
- A captura via `input()` recebe anotações em uma única linha por execução; colagens com quebras de linha são interrompidas na primeira quebra.
- Textos muito extensos podem ser truncados ou exceder o limite configurado em `GEMINI_MAX_TOKENS` ou a janela de contexto do modelo.

## Link do Vídeo de Demonstração
[Inserir link do YouTube não listado aqui antes da entrega]
