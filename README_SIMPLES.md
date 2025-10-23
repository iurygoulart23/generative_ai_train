# Sistema de Agentes SIMPLES

Sistema básico com 2 agentes que respondem perguntas:
- **Agente SQL**: Faz consultas em dados do BigQuery
- **Agente RAG**: Responde perguntas sobre o manual de boardgames (PDF)

## 📁 Estrutura

```
app/
├── main.py              ← COMEÇE AQUI! Exemplo de uso
├── orquestrador.py      ← Decide qual agente usar
├── agente_sql.py        ← Agente para consultas SQL
├── agente_rag.py        ← Agente para perguntas sobre boardgames
└── services/
    └── create_rag.py    ← Script para processar o PDF
data/
└── create_boardgame.pdf ← Manual de boardgames
```

## 🚀 Como Usar (3 passos)

### PASSO 1: Configurar

```bash
# Copiar arquivo de exemplo
cp .env.example .env

# Editar .env e preencher:
# GOOGLE_CLOUD_PROJECT=seu-projeto-aqui
# BIGQUERY_DATASET=seu-dataset (se for usar SQL)
```

### PASSO 2: Processar o PDF

```bash
# Este comando vai:
# 1. Ler o PDF em data/create_boardgame.pdf
# 2. Dividir em pedaços
# 3. Criar embeddings (vetores)
# 4. Salvar no Firestore

python app/services/create_rag.py
```

### PASSO 3: Fazer perguntas!

```bash
python app/main.py
```

## 💡 Como Funciona

### 1️⃣ Você faz uma pergunta

```python
from app.orquestrador import Orquestrador

orquestrador = Orquestrador()
orquestrador.perguntar("Como criar um protótipo de boardgame?")
```

### 2️⃣ O Orquestrador decide qual agente usar

```
Pergunta é sobre dados/SQL? → Agente SQL
Pergunta é sobre boardgames? → Agente RAG
```

### 3️⃣ O agente processa e responde

**Agente RAG:**
1. Busca pedaços similares no Firestore
2. Manda para o Gemini com contexto
3. Gemini gera resposta baseada no PDF

**Agente SQL:**
1. Gemini cria SQL da pergunta
2. Executa no BigQuery
3. Retorna resultados

## 📝 Exemplos de Perguntas

### Para o Agente RAG (manual de boardgames):
- "Como criar um protótipo de jogo?"
- "Quais são as mecânicas de boardgame?"
- "O que preciso para começar a desenvolver um jogo?"
- "Como fazer playtesting?"

### Para o Agente SQL (BigQuery):
- "Quantos produtos tem no banco?"
- "Liste os 10 clientes com mais compras"
- "Qual o faturamento total?"

## 🔧 Arquivos Importantes

### `app/services/create_rag.py`
Processa o PDF e salva no Firestore.

**O que faz:**
1. Lê PDF com `pypdf`
2. Divide texto em pedaços de ~1000 caracteres
3. Cria embedding de cada pedaço com `text-embedding-004`
4. Salva no Firestore com embedding

### `app/agente_rag.py`
Responde perguntas sobre o manual.

**Como funciona:**
1. Cria embedding da pergunta
2. Busca pedaços similares no Firestore (top 3)
3. Junta os pedaços como contexto
4. Gemini gera resposta usando o contexto

### `app/agente_sql.py`
Faz consultas SQL no BigQuery.

**Como funciona:**
1. Gemini converte pergunta em SQL
2. Executa SQL no BigQuery
3. Retorna resultados

### `app/orquestrador.py`
Decide qual agente chamar.

**Como funciona:**
1. Pergunta para o Gemini qual agente usar
2. Chama o agente escolhido
3. Retorna resposta

### `app/main.py`
Exemplo simples de uso.

## ⚙️ Configuração do Google Cloud

### 1. Criar Projeto
```bash
gcloud projects create seu-projeto-id
gcloud config set project seu-projeto-id
```

### 2. Habilitar APIs
```bash
gcloud services enable aiplatform.googleapis.com
gcloud services enable firestore.googleapis.com
gcloud services enable bigquery.googleapis.com
```

### 3. Criar Credenciais
```bash
gcloud auth application-default login
```

### 4. Firestore (para RAG)
- Vá em console.cloud.google.com
- Ative o Firestore
- Escolha modo "Native"
- Região: us-central1

### 5. BigQuery (para SQL) - OPCIONAL
- Crie um dataset
- Adicione tabelas com dados
- Configure BIGQUERY_DATASET no .env

## 🐛 Problemas Comuns

### "Module not found"
```bash
pip install -e .
```

### "Permission denied"
```bash
gcloud auth application-default login
```

### "Firestore collection not found"
Execute primeiro:
```bash
python app/services/create_rag.py
```

### "BigQuery dataset not found"
Configure BIGQUERY_DATASET no .env com um dataset que existe.

## 📚 Dependências

As principais bibliotecas usadas:
- `langchain` - Framework de IA
- `langchain-google-vertexai` - Integração com Gemini
- `google-cloud-firestore` - Banco de dados vetorial
- `google-cloud-bigquery` - Consultas SQL
- `pypdf` - Leitura de PDFs

Instale tudo com:
```bash
pip install -e .
```

## 🎯 Resumo Rápido

1. **Configure** `.env` com seu projeto Google Cloud
2. **Processe** o PDF com `python app/services/create_rag.py`
3. **Use** com `python app/main.py`

Pronto! Sistema funcionando! 🚀

---

**Dúvidas?** Veja os comentários nos arquivos `.py`
