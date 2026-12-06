# ResumoSmart — Organizador Inteligente de Notas de Estudo

Aplicação CLI em Python desenvolvida para o projeto **P0**, utilizando a API do Google Gemini (`google-genai`) para transformar anotações brutas e desorganizadas de aula em resumos acadêmicos estruturados.

## 1. Problema e Justificativa
Estudantes universitários acumulam anotações rápidas e fragmentadas durante aulas e leituras, exigindo alto esforço manual para transformá-las em material útil de revisão. O **ResumoSmart** automatiza essa síntese gerando conceitos-chave, explicações simplificadas e perguntas de revisão a partir de texto livre — uma tarefa inviável apenas com regras fixas ou expressões regulares devido à variedade de estilos, abreviações e contextos acadêmicos na escrita humana.

## 2. Público-Alvo
Estudantes universitários, pós-graduandos e pesquisadores que desejam transformar rapidamente notas de estudo em guias estruturados de revisão via terminal.

## 3. Tecnologias Utilizadas
- **Python 3.10+**
- **Google Gemini API** (padrão `gemini-2.5-flash-lite`)
- **google-genai** (SDK oficial)
- **python-dotenv** (carregamento de variáveis de ambiente)

## 4. Arquitetura Modular e Limites
- `src/config.py`: carregamento e validação das variáveis de ambiente (`.env`), impedindo execução com chave ausente ou placeholder.
- `src/processor.py`: validação das anotações de entrada, montagem do prompt estruturado, validação da resposta e formatação de saída.
- `src/llm_client.py`: integração encapsulada com o SDK `google-genai` e tradução de erros de autenticação, rede, timeout ou resposta vazia para exceções amigáveis.
- `src/exceptions.py`: hierarquia de exceções controladas para evitar stack traces crus no terminal.
- `main.py`: orquestrador CLI em 6 etapas (captura, configuração, prompt, chamada ao modelo, validação e exibição).

**Escopo:** aplicação CLI local sem banco de dados, interface web ou pipeline RAG.

## 5. Instalação e Configuração

### 5.1. Clonar o repositório
```bash
git clone https://github.com/Jpbc-1/TrendsIA-P0.git
cd TrendsIA-P0
```

### 5.2. Criar e ativar o ambiente virtual
```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/macOS:
source .venv/bin/activate
```

### 5.3. Instalar dependências
```bash
pip install -r requirements.txt
```

### 5.4. Configurar as credenciais
Copie o arquivo `.env.example` para `.env` e preencha com sua chave real da API do Gemini:
```env
GEMINI_API_KEY=sua_chave_real_aqui
GEMINI_MODEL=gemini-2.5-flash-lite
```

## 6. Como Executar
```bash
python main.py
```

### Exemplo de Entrada
```text
Cole suas anotações de estudo e pressione Enter:
> aula SO - escalonamento CPU: FIFO simples mas sofre efeito comboio; SJF otimo p/ tempo medio de espera mas precisa estimar burst; Round Robin usa quantum fixo bom p/ sistemas interativos
```

### Exemplo de Saída Esperada
```text
============================================================
RESUMO ACADÊMICO ESTRUTURADO
============================================================
## 1. Conceitos-chave
- **Escalonamento de CPU:** mecanismo do sistema operacional que decide qual processo pronto usa o processador.
- **FIFO (First-In, First-Out):** atende processos por ordem de chegada; pode gerar o efeito comboio.
- **SJF (Shortest Job First):** prioriza o processo com menor tempo de execução restante estimado, reduzindo o tempo médio de espera.
- **Round Robin:** alterna processos em fatias fixas de tempo (*quantum*), favorecendo responsividade em sistemas interativos.

## 2. Explicações simplificadas
- No **FIFO**, um processo muito longo na frente atrasa todos os menores atrás dele (efeito comboio).
- O **SJF** minimiza a espera média na teoria, mas depende de prever quanto tempo cada tarefa vai durar.
- O **Round Robin** evita que um único processo monopolize a CPU ao impor pausas regulares baseadas no *quantum*.

## 3. Perguntas de revisão
1. Por que o algoritmo FIFO pode causar o chamado efeito comboio?
2. Qual é a principal limitação prática do escalonamento SJF?
3. Em que tipo de sistema o Round Robin é mais indicado e qual o papel do *quantum*?
============================================================
```

## 7. Cenários Reais vs. Cenários Simulados
- **Testes reais (com API):** exigem `.env` com `GEMINI_API_KEY` válida e conexão com a internet. Permitem validar qualidade da síntese, latência real e comportamento de credenciais reais.
- **Testes simulados (offline):** simulam respostas do SDK `google-genai` ou injetam exceções (`APIError` de credencial inválida, `TimeoutError`, resposta vazia, entrada vazia) sem consumir cota nem depender de rede.

## 8. Limitações Conhecidas
- Depende de conexão ativa com a internet e disponibilidade da API do Gemini para execuções reais.
- Entrada via terminal em linha única por execução; textos muito extensos podem atingir o limite de contexto do modelo configurado.
