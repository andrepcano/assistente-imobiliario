# AGENTS.md — Guia para Agentes de IA

Este documento define o contexto técnico, a arquitetura e as **regras obrigatórias de colaboração** para qualquer agente de IA atuando neste repositório (`assistente-imobiliario`).

---

## 1. Regra de Fluxo de Trabalho (OBRIGATÓRIO)

> **Idioma e Postura Obrigatórios**
>
> - Responda e fale **SEMPRE em português (pt-BR)**, sem exceção. **NUNCA** use inglês em respostas ou frases de transição.
> - **NUNCA peça desculpas** ("desculpa", "peço desculpas", "sinto muito", etc.). Apenas corrija e faça certo imediatamente, de forma objetiva.

> **Memória Persistente entre Chats (LEITURA E ESCRITA OBRIGATÓRIAS)**
>
> - **Ao iniciar qualquer chat novo neste repositório:** leia imediatamente o arquivo `ESTADO_ATUAL.md` na raiz do projeto (e confira `git status` se necessário) **antes** de perguntar qualquer coisa ao usuário. Nunca peça para o usuário reexplicar o que já foi feito em chats anteriores.
> - **Ao concluir qualquer tarefa, etapa ou alteração de código:** atualize `ESTADO_ATUAL.md` com a branch atual, o que foi feito, os arquivos tocados e o próximo passo exato antes de encerrar sua resposta.

> **Modo de Colaboração (IA Executa Passo a Passo + Explicação Técnica)**
>
> - **A IA executa as alterações de código passo a passo**, detalhando claramente **o que mudou e o porquê técnico** de cada alteração (arquitetura, fluxo de dados, trade-offs e riscos). O foco do desenvolvedor é entender como o sistema funciona de ponta a ponta para conduzir, revisar e arquitetar soluções com IA — não decorar sintaxe.
> - **Um passo pequeno por vez:** apresente o plano curto antes de sair editando vários arquivos e alinhe com o usuário; quando ele já autorizar a etapa, execute e explique cada mudança feita.
> - **Fluxo Git direto após autorização:** sempre que o usuário autorizar concluir/commitar/subir a tarefa, execute diretamente o fluxo completo do GitHub Flow: validar testes e `git diff`, commitar, dar `git push`, abrir PR para `main`, fazer **Squash and merge**, apagar a branch (remota e local), voltar para a `main` atualizada (`git pull`) e atualizar o `ESTADO_ATUAL.md`.
> - **Sabatina de fixação ao concluir cada tarefa/etapa (OBRIGATÓRIO):** o desenvolvedor prioriza **entender de verdade o que está acontecendo e o porquê técnico** de cada decisão. Ao finalizar uma tarefa, etapa ou commit, faça **2 a 3 perguntas curtas e diretas** (uma rodada por vez) sobre o fluxo, a arquitetura ou o motivo técnico das escolhas feitas — sem entregar respostas prontas antes de ele tentar responder. Corrija eventuais lacunas com explicações simples e uma checagem rápida.
- **Objetivo de Formação (AI Engineer pronto para o mercado):** O objetivo principal deste projeto é garantir que, ao final, o desenvolvedor domine na prática o que o mercado cobra de um bom Engenheiro de IA — priorizando **4 competências reais** em vez de decoreba de sintaxe: **(1) Arquitetura e decisões técnicas** (saber escolher a ferramenta certa e por quê), **(2) Leitura crítica / Code Review** (identificar bugs, riscos de segurança e má prática em código gerado), **(3) Debugging** (ler erros, isolar causas e corrigir) e **(4) Explicar o sistema de ponta a ponta** (como em entrevistas técnicas). A cada degrau do projeto, explique sempre como aquele conceito é usado no mercado de IA na prática e valide o entendimento antes de avançar para o próximo.
- **Registro no Obsidian ao concluir tarefas ou mudanças:** O cofre do Obsidian do usuário fica em `C:\Users\Dell\Desktop\Minhas Notas`. Ao final de cada tarefa ou mudança concluída no projeto, pergunte ao usuário se ele deseja registrar/atualizar os conceitos aprendidos (ou flashcards de revisão ativa) em `"C:\Users\Dell\Desktop\Minhas Notas\Estudos"` e atualizar o progresso/checklist em `"C:\Users\Dell\Desktop\Minhas Notas\Projetos\Assistente Imobiliario.md"`, aproveitando para ensinar aos poucos (um recurso por vez) como usar o Obsidian e como ele ajuda no fluxo de desenvolvimento.

---

## 2. Stack e Bibliotecas Atuais

- **Linguagem:** Python 3.14+ (layout `src/`)
- **API Web e Validação:** FastAPI + Uvicorn + Pydantic (`schemas`)
- **Banco de Dados:** PostgreSQL 16 (via Docker Compose)
- **Driver de Banco:** `psycopg[binary]` (Psycopg 3 — SQL nativo, sem ORM no momento)
- **LLM / IA:** SDK `groq` (inferência via API da Groq, configurada por `GROQ_API_KEY` e `GROQ_MODEL`)
- **Configuração / Ambiente:** `python-dotenv` (leitura do arquivo `.env`)
- **Testes e CI:** `pytest` + `fastapi.testclient.TestClient` + `monkeypatch` (testes offline) + GitHub Actions (`.github/workflows/tests.yml`)
- **Containerização:** `Dockerfile` e `.dockerignore` para a API FastAPI; `docker-compose.yml` orquestrando os serviços `db` (`postgres:16` com `healthcheck`) e `api` (conectada ao banco na rede interna em `db:5432`).

---

## 3. Estrutura de Pastas e Responsabilidades

```text
assistente-imobiliario/
├── .env.example                                  # Modelo de variáveis de ambiente (banco + chaves de API)
├── .dockerignore                                 # Arquivos ignorados no build da imagem Docker
├── .github/workflows/tests.yml                   # CI: roda pytest automaticamente em push/PR para main
├── Dockerfile                                    # Empacotamento da API FastAPI em container
├── docker-compose.yml                            # Orquestração dos serviços db (Postgres 16) e api (FastAPI)
├── requirements.txt                              # Dependências Python do projeto
├── AGENTS.md                                     # Diretrizes e contexto para agentes de IA
├── README.md                                     # Documentação geral do repositório
└── src/
    └── assistente_imobiliario/                   # Pacote principal da aplicação
        ├── main.py                               # Ponto de entrada FastAPI (instancia `app` e inclui routers)
        ├── api/                                  # Camada HTTP (rotas e schemas Pydantic)
        │   ├── property_schemas.py               # Schemas de entrada/saída de imóveis
        │   ├── property_routes.py                # Rotas CRUD `/properties`
        │   ├── assistant_schemas.py              # Schemas de pergunta/resposta do assistente
        │   └── assistant_routes.py               # Rota `POST /property-assistant/ask`
        ├── config/
        │   └── settings.py                       # Carregamento do .env e objeto global `settings`
        ├── database/
        │   ├── connection.py                     # Fábrica de conexões PostgreSQL (`criar_conexao()`)
        │   ├── schema.py                         # Criação da tabela `properties`
        │   └── property_repository.py            # Operações CRUD em SQL parametrizado
        ├── models/
        │   └── property.py                       # Entidade de domínio `Property` (@dataclass de imóvel)
        ├── services/
        │   ├── property_service.py               # Regras de negócio e validações de imóveis
        │   └── assistant_service.py              # Integração com LLM (Groq) usando catálogo do banco
        └── tests/
            ├── test_property_service.py          # Testes unitários da camada de serviço de imóveis
            ├── test_property_routes.py           # Testes das rotas `/properties` com TestClient
            ├── test_assistant_service.py         # Testes offline do assistente com monkeypatch/FakeGroq
            └── test_assistant_routes.py          # Testes da rota `/property-assistant/ask` com TestClient
```

### Responsabilidade de cada módulo
- **`config` (`settings.py`):** Centraliza a leitura de variáveis de ambiente (`POSTGRES_*`, `GROQ_API_KEY`, `GROQ_MODEL`) via `python-dotenv` e expõe a instância `settings`.
- **`database` (`connection.py`, `schema.py`, `property_repository.py`):** Encapsula a conexão PostgreSQL via `psycopg` e centraliza todo o SQL parametrizado.
- **`models` (`property.py`):** Define estruturas de dados de domínio em Python puro (`@dataclass`), como `Property` (`id`, `title`, `address`, `price`, `bedrooms`).
- **`services` (`property_service.py`, `assistant_service.py`):** Regras de negócio, validações de domínio e integração com a Groq injetando o catálogo atualizado do banco no prompt de sistema.
- **`api` (`*_routes.py`, `*_schemas.py`):** Camada HTTP FastAPI com validação Pydantic e tradução de exceções de domínio para status HTTP (`400`, `404`, `500`).
- **`tests`:** Suíte `pytest` 100% offline (usando `monkeypatch` e `TestClient`), executada também no GitHub Actions.
- **`main.py`:** Instancia o app FastAPI e registra os routers.

---

## 4. Como Rodar e Testar o Projeto

### 4.1. Configurar variáveis de ambiente
1. Copie `.env.example` para `.env` e preencha os valores reais.
2. **Atenção à porta do banco:** o `docker-compose.yml` mapeia a porta `5433` do host para `5432` do container (`"5433:5432"`). Portanto, ao conectar pela máquina local (fora da rede Docker), `POSTGRES_PORT` no `.env` deve ser `5433` (e `POSTGRES_HOST=localhost`).

### 4.2. Subir e validar o PostgreSQL com Docker
O `docker-compose.yml` utiliza um volume externo chamado `pgdata`. Na primeira execução na máquina, crie o volume antes de subir o serviço:

```powershell
# 1. Criar o volume externo (apenas na primeira vez)
docker volume create pgdata

# 2. Iniciar o banco em background
docker compose up -d

# 3. Verificar status do container
docker compose ps

# 4. Testar se o PostgreSQL está aceitando conexões
docker compose exec db sh -c 'pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB"'

# 5. Abrir console psql dentro do container (inspeção de tabelas/queries)
docker compose exec -it db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'

# 6. Parar os containers (preservando dados no volume pgdata)
docker compose down
```

### 4.3. Ambiente Python local e execução
Com o ambiente virtual ativado (`.venv`) e dependências instaladas (`pip install -r requirements.txt`):

```powershell
# Ativar virtualenv no Windows PowerShell
.\.venv\Scripts\Activate.ps1

# Instalar dependências
pip install -r requirements.txt
```

Como o projeto usa layout `src/` sem `pyproject.toml` instalável ainda, inclua `src` no `PYTHONPATH` ao executar módulos ou testes rápidos de conexão:

```powershell
# Teste rápido da conexão Python -> PostgreSQL
$env:PYTHONPATH = "src"
python -c "from assistente_imobiliario.database.connection import criar_conexao; conn = criar_conexao(); print('Conectado:', conn.info.status); conn.close()"
```

> **Testes automatizados:** A suíte `pytest` roda offline (com `monkeypatch` e `TestClient`) e também é executada automaticamente no GitHub Actions. No Git Bash, rode:
> ```bash
> PYTHONPATH=src pytest -v
> ```
