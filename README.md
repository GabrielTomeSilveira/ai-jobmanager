# 🤖 AI Job Manager

> **Extensão Firefox + IA Local + Dashboard** para automatizar análise de vagas do LinkedIn

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red.svg)](https://streamlit.io)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2+-green.svg)](https://langchain-ai.github.io/langgraph/)
[![Ollama](https://img.shields.io/badge/Ollama-Local-orange.svg)](https://ollama.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📖 Sobre o Projeto

O **AI Job Manager** é uma ferramenta completa que automatiza a análise de vagas de emprego do LinkedIn usando IA local. Ele extrai dados da vaga, compara com seu currículo, gera um score de compatibilidade e cria uma carta de apresentação otimizada para LinkedIn Premium (400 caracteres).

### ✨ Funcionalidades

- 🦊 **Extensão Firefox** - Integração direta no LinkedIn
- 🤖 **IA Local (Ollama)** - Processamento privado, sem custos de API
- 🧠 **LangGraph** - Orquestração de agentes com estado
- 📊 **Dashboard Streamlit** - Acompanhamento de todas as análises
- 💾 **SQLite** - Histórico persistente de vagas analisadas
- ✉️ **Carta Premium** - Mensagens otimizadas (400 caracteres)

---

## 🏗️ Arquitetura

   ┌─────────────────────────────────────────────────────────────────┐
   │                        AI Job Manager                           │
   ├─────────────────────────────────────────────────────────────────┤
   │                                                                 │
   │  ┌─────────────┐      ┌─────────────┐       ┌─────────────┐     │
   │  │   Firefox   │────▶│   FastAPI   │ ────▶│   Ollama    │     │
   │  │  Extension  │      │   Backend   │       │  (Local LLN)│     │
   │  └─────────────┘      └──────┬──────┘       └─────────────┘     │
   │                              │                                  │
   │                              ▼                                  │
   │                       ┌─────────────┐                           │
   │                       │   SQLite    │                           │
   │                       │  Database   │                           │
   │                       └──────┬──────┘                           │
   │                             │                                   │
   │                             ▼                                   │
   │                       ┌─────────────┐                           │
   │                       │  Streamlit  │                           │
   │                       │  Dashboard  │                           │
   │                       └─────────────┘                           │
   │                                                                 │
   └─────────────────────────────────────────────────────────────────┘


---

## 🚀 Instalação

### Pré-requisitos

- Python 3.10+
- Firefox Browser
- Ollama instalado
- Git

### Passo 1: Clonar Repositório

```bash
git clone https://github.com/seu-usuario/ai-job-manager.git
cd ai-job-manager
```

# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou: venv\Scripts\activate  # Windows

# Instalar pacotes
pip install -r requirements.txt

# Instalar Ollama (Linux)
curl -fsSL https://ollama.com/install.sh | sh

# Baixar modelo (recomendado para 4GB RAM)
ollama pull llama3.2:1b

# Ou modelo mais inteligente (8GB+ RAM)
ollama pull llama3.2:3b

# Iniciar servidor
ollama server

# Copiar arquivo de exemplo
cp .env.example .env

# Editar com suas configurações
nano .env

# Ollama (Local - Gratuito)
OLLAMA_ENABLED=true
OLLAMA_MODEL=llama3.2:1b
OLLAMA_BASE_URL=http://localhost:11434

# CV Path (seu currículo em PDF)
CV_PATH=/caminho/para/seu/curriculo.pdf

# Database
DB_PATH=./jobs.db

# Server
HOST=127.0.0.1
PORT=8000

    Abra Firefox
    Digite about:debugging na barra de endereço
    Clique em "Este Firefox"
    Clique em "Carregar Pacote Temporário"
    Selecione firefox-extension/manifest.json

---

🎯 Uso Iniciar Backend

```bash
python backend/main.py
```

Iniciar Dashboard

```bash
streamlit run dashboard/app.py --server.port 8501
```

Ou Usar Script Único
```bash
sh run_all.sh
```

Analisar Vagas

    Abra o LinkedIn Jobs
    Navegue até uma vaga específica
    Role a página até carregar "Sobre a vaga"
    Clique no ícone da extensão
    Clique em "Analisar Vaga"
    Aguarde 30-60 segundos
    Veja o resultado no popup ou dashboard

---

📁 Estrutura do Projeto

ai-job-manager/
├── backend/
│   └── main.py              # API FastAPI
├── src/
│   ├── graph/
│   │   ├── state.py         # Definição do estado LangGraph
│   │   ├── nodes.py         # Nós do grafo (fetch, analyze, draft)
│   │   └── workflow.py      # Construção do LangGraph
│   ├── tools/
│   │   ├── llm_client.py    # Cliente Ollama/DeepSeek
│   │   └── database.py      # SQLite database
│   ├── cv_parser.py         # Leitor de PDF do currículo
│   └── config.py            # Configurações globais
├── firefox-extension/
│   ├── manifest.json        # Configuração da extensão
│   ├── popup.html           # Interface do popup
│   ├── popup.js             # Lógica do popup
│   └── content.js           # Extração de dados do LinkedIn
├── dashboard/
│   └── app.py               # Dashboard Streamlit
├── scripts/
│   └── view_last_analyses.py # Script CLI para ver análises
├── .env                     # Variáveis de ambiente
├── .env.example             # Exemplo de .env
├── requirements.txt         # Dependências Python
├── run_all.sh               # Script para rodar tudo
└── README.md                # Este arquivo
---

📊 Dashboard
O dashboard mostra:

    📈 Métricas Principais - Total de vagas, score médio, recomendadas
    📌 Últimas Vagas - Lista das análises recentes
    🏢 Top Empresas - Empresas com mais vagas analisadas
    💾 Exportação - Baixe dados em JSON ou CSV

Acesse em: http://localhost:8501