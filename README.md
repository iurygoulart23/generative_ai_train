# Sistema de Agentes com IA

Sistema de IA com 2 agentes especializados:
- **Agente RAG**: Responde perguntas sobre o manual de boardgames (PDF)
- **Agente SQL**: Faz consultas no Google BigQuery

## Início Rápido (3 passos)

### Passo 1: Configurar (fazer 1 vez)

```bash
# 1. Copie o arquivo de exemplo
cp .env.example .env

# 2. Edite o .env e coloque seu projeto
# GOOGLE_CLOUD_PROJECT=seu-projeto-id-aqui

# 3. Faça login no Google Cloud
gcloud auth application-default login

# 4. Instale as bibliotecas
pip install -e .
```

### Passo 2: Processar PDF (fazer 1 vez)

```bash
python app/services/create_rag.py
```

O que ele faz:
- Lê o PDF em `data/create_boardgame.pdf`
- Divide em pedaços
- Cria embeddings
- Salva no Firestore

Demora: ~3 minutos

### Passo 3: Usar!

```bash
python app/main.py
```

## Estrutura do Projeto

```
app/
├── main.py                                  ← COMECE AQUI!
│
├── orchestrator/
│   └── gemini_orchestrator.py              ← Decide qual agente usar
│
├── agents/
│   ├── rag_agent.py                        ← Agente do manual
│   └── sql_agent.py                        ← Agente SQL
│
└── services/
    └── create_rag.py                       ← Processa PDF (executar 1 vez)
```

## Como Funciona

```
Você faz pergunta
    ↓
GeminiOrchestrator decide
    ↓
┌──────────────┬──────────────┐
│ AgenteSQL    │ AgenteRAG    │
│ (BigQuery)   │ (Firestore)  │
└──────────────┴──────────────┘
    ↓
Resposta
```

### Fluxo Detalhado

```
VOCÊ FAZ PERGUNTA
"Como criar um protótipo de boardgame?"
         ↓
ORQUESTRADOR (Gemini analisa)
         ↓
    ┌────┴────┐
    ↓         ↓
AGENTE SQL  AGENTE RAG
    │         │
    │         ├─ 1. Cria embedding da pergunta
    │         ├─ 2. Busca no Firestore (pedaços similares)
    │         └─ 3. Gemini gera resposta com contexto
    │
RESPOSTA
"Para criar um protótipo, você precisa..."
```

## Modificar Perguntas

Edite `app/main.py` (linha ~42):

```python
perguntas = [
    "Como criar um protótipo de boardgame?",
    "Quais mecânicas de jogo existem?",
    "Como fazer playtesting?",

    # Descomente se tiver BigQuery:
    # "Quantos produtos tem na tabela?",
]
```

## Processamento do PDF

```
create_rag.py (EXECUTAR 1 VEZ)
    ↓
1. Lê PDF (data/*.pdf)
    ↓
2. Divide em pedaços (~1000 caracteres)
    ↓
3. Cria embedding (vetor numérico)
    ↓
4. Salva no Firestore
    ↓
FIRESTORE
├─ chunk_1 {texto: "...", embedding: [...]}
├─ chunk_2 {texto: "...", embedding: [...]}
└─ ...
```

## Fluxo RAG Detalhado

```
Pergunta: "Como criar protótipo?"
    ↓
Embedding: [0.23, 0.45, 0.78, ...]
    ↓
Busca no Firestore (similaridade)
    ↓
Pedaços encontrados:
┌────────────────────────────────┐
│ "Para criar protótipo..."      │ Score: 0.92
│ "Use papel no início..."       │ Score: 0.87
│ "Teste com pessoas..."         │ Score: 0.81
└────────────────────────────────┘
    ↓
Contexto para Gemini
    ↓
Resposta: "Para criar um protótipo de boardgame,
você deve começar usando materiais simples..."
```

## Tipos de Perguntas

**Agente RAG** (boardgames):
- "Como criar um jogo?"
- "O que é worker placement?"
- "Como fazer balanceamento?"
- "Que componentes preciso?"

**Agente SQL** (BigQuery - precisa configurar):
- "Quantos produtos tem?"
- "Liste os 10 mais vendidos"
- "Qual o total de vendas?"

## Configuração

### Google Cloud

```bash
# Fazer login
gcloud auth application-default login

# Habilitar APIs
gcloud services enable aiplatform.googleapis.com
gcloud services enable firestore.googleapis.com
gcloud services enable bigquery.googleapis.com
```

### Firestore

1. Acesse: https://console.cloud.google.com/firestore
2. Clique em "Create Database"
3. Escolha "Native mode"
4. Região: us-central1
5. Clique em "Create"

### BigQuery (opcional)

1. Crie um dataset
2. Adicione tabelas com dados
3. Configure `BIGQUERY_DATASET` no `.env`

## Erros Comuns

```bash
# "Module not found"
pip install -e .

# "GOOGLE_CLOUD_PROJECT not set"
# Configure o arquivo .env

# "Permission denied"
gcloud auth application-default login

# "Collection not found"
python app/services/create_rag.py
```

## Arquivos Importantes

| Arquivo | Descrição |
|---------|-----------|
| `app/main.py` | Exemplo de uso - MODIFIQUE AS PERGUNTAS AQUI |
| `app/orchestrator/gemini_orchestrator.py` | Orquestrador que decide qual agente usar |
| `app/agents/rag_agent.py` | Agente RAG (manual de boardgames) |
| `app/agents/sql_agent.py` | Agente SQL (BigQuery) |
| `app/services/create_rag.py` | Processa PDF - EXECUTAR UMA VEZ |
| `.env` | Configurações - CRIAR este arquivo |

## Personalizar

### Usar seu próprio PDF

1. Coloque em `data/seu_arquivo.pdf`
2. Edite `app/services/create_rag.py` (linha ~100):
   ```python
   pdf_path = "data/seu_arquivo.pdf"
   ```
3. Execute: `python app/services/create_rag.py`

### Mudar tamanho dos pedaços

Em `app/services/create_rag.py` (linha ~60):
```python
pedacos = dividir_texto(texto, tamanho=1000)  # Mude aqui
```

## Uso Programático

```python
from app.orchestrator import GeminiOrchestrator

orquestrador = GeminiOrchestrator()
resposta = orquestrador.perguntar("Como criar um jogo?")
print(resposta)
```

## Tecnologias

- **Gemini 2.0** - Modelo de IA da Google
- **Firestore** - Banco vetorial para RAG
- **BigQuery** - Consultas SQL (opcional)
- **LangChain** - Framework de IA
- **Vertex AI** - Plataforma Google Cloud AI

## Dependências

```toml
langchain>=0.1.0
langchain-google-vertexai>=1.0.0
google-cloud-aiplatform>=1.40.0
google-cloud-bigquery>=3.11.0
google-cloud-firestore>=2.14.0
python-dotenv>=1.0.0
pypdf>=3.17.0
langchain-community>=0.0.1
```

Instale com: `pip install -e .` ou use direto `uv run main.py`

## Comandos Essenciais

```bash
# Primeira vez (configurar)
pip install -e .
cp .env.example .env
# Edite .env
gcloud auth application-default login

# Processar PDF (1 vez)
python app/services/create_rag.py

# Usar
python app/main.py
```

## O que você aprende

- RAG (Retrieval Augmented Generation)
- Embeddings e busca semântica
- Orquestração de agentes com IA
- Integração com Google Cloud AI
- Gemini, Firestore e BigQuery

## Documentação Extra

- `README_SIMPLES.md` - Explicação técnica resumida

---

**Comece agora:** `python app/main.py`
