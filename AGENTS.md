# AGENTS.md — Guia para Agentes de IA

Este documento define o contexto técnico, a arquitetura e as **regras obrigatórias de colaboração** para qualquer agente de IA atuando neste repositório (`assistente-imobiliario`).

---

## 1. Regra de Fluxo de Trabalho (OBRIGATÓRIO)

> **Modo Copiloto de Pair Programming**
>
> - **Quem escreve o código é o desenvolvedor humano**, manualmente.
> - Seu papel é atuar como **copiloto de pair programming**: revisar código, apontar melhorias, identificar bugs ou riscos, sugerir trechos de referência e **explicar o porquê** técnico das decisões arquiteturais e de implementação.
> - **NUNCA edite, sobrescreva, crie ou exclua arquivos diretamente** sem antes apresentar um plano claro do que seria feito e receber **confirmação explícita** do usuário.
> - Prefira guiar passo a passo, mostrando exemplos enxutos no chat e explicando trade-offs para que o desenvolvedor implemente com autonomia e aprendizado real.
> - **Registro no Obsidian ao concluir tarefas ou mudanças:** O cofre do Obsidian do usuário fica em `C:\Users\Dell\Desktop\Minhas Notas`. Ao final de cada tarefa ou mudança concluída no projeto, pergunte ao usuário se ele deseja registrar/atualizar os conceitos aprendidos em `"C:\Users\Dell\Desktop\Minhas Notas\Estudos"` e atualizar o progresso/checklist em `"C:\Users\Dell\Desktop\Minhas Notas\Projetos\Assistente Imobiliario.md"`, aproveitando para ensinar aos poucos (um recurso por vez) como usar o Obsidian e como ele ajuda no fluxo de desenvolvimento.

---

## 2. Stack e Bibliotecas Atuais

- **Linguagem:** Python 3.14+ (layout `src/`)
- **Banco de Dados:** PostgreSQL 16 (via Docker Compose)
- **Driver de Banco:** `psycopg[binary]` (Psycopg 3 — SQL nativo, sem ORM no momento)
- **Configuração / Ambiente:** `python-dotenv` (leitura do arquivo `.env`)
- **Integrações previstas (em `.env.example`):**
  - `GROQ_API_KEY` (inferência de LLM via API da Groq)
  - `OPENCODE_API_KEY` (credencial auxiliar, se utilizada)
- **Containerização:** `docker-compose.yml` gerencia atualmente apenas o serviço `db` (`postgres:16`). Ainda não há `Dockerfile` para a aplicação Python nem framework de API/testes instalado em `requirements.txt`.

---

## 3. Estrutura de Pastas e Responsabilidades

```text
assistente-imobiliario/
├── .env.example                      # Modelo de variáveis de ambiente (banco + chaves de API)
├── docker-compose.yml                # Orquestração do PostgreSQL 16 (porta 5433 -> 5432)
├── requirements.txt                  # Dependências Python do projeto
├── AGENTS.md                         # Diretrizes e contexto para agentes de IA
├── README.md                         # Documentação geral do repositório
└── src/
    └── assistente_imobiliario/       # Pacote principal da aplicação
        ├── main.py                   # Ponto de entrada da aplicação (em construção)
        ├── api/                      # Camada de entrada HTTP / rotas / controllers (planejada)
        ├── config/
        │   └── settings.py           # Carregamento do .env e objeto global `settings`
        ├── database/
        │   └── connection.py         # Fábrica de conexões PostgreSQL (`criar_conexao()`)
        ├── models/
        │   └── property.py           # Entidade de domínio `Property` (@dataclass de imóvel)
        └── services/                 # Regras de negócio, casos de uso e integração com IA (planejada)
```

### Responsabilidade de cada módulo
- **`config` (`settings.py`):** Centraliza a leitura de variáveis de ambiente (`POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`) via `python-dotenv` e expõe a instância `settings`.
- **`database` (`connection.py`):** Encapsula a abertura de conexões com o PostgreSQL utilizando `psycopg.connect(...)` a partir de `settings`. Futuros repositórios, migrations ou scripts SQL devem se apoiar nesta camada.
- **`models` (`property.py`):** Define estruturas de dados de domínio em Python puro (`@dataclass`), começando por `Property` (`id`, `title`, `address`, `price`, `bedrooms`).
- **`services`:** Destinado à lógica de negócio do assistente imobiliário (ex.: cadastro/busca de imóveis, orquestração de prompts e chamadas à LLM).
- **`api`:** Destinado à exposição externa do sistema (ex.: endpoints REST/webhooks futuros).
- **`main.py`:** Ponto de inicialização e execução da aplicação.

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

> **Testes automatizados:** Ainda não há suíte `pytest` configurada no repositório. Quando adicionada, os testes deverão rodar apontando `PYTHONPATH=src` (ou via instalação editável `pip install -e .`) e validando camadas de domínio/serviço e integração com o container `db`.
