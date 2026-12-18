from contextlib import asynccontextmanager
from fastapi import FastAPI
from .api.property_routes import router as property_router
from .api.assistant_routes import router as assistant_router
from .database.schema import criar_tabelas_property

# Comando para subir a API no Git Bash:
# PYTHONPATH=src uvicorn assistente_imobiliario.main:app --reload

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Roda uma vez quando a API liga (abertura da loja)
    criar_tabelas_property()
    yield
    # Roda quando a API desliga (fechamento da loja - por enquanto nada)

# Cria a instância principal da aplicação FastAPI ("recepção" da API)
app = FastAPI(title="API de Imoveis", lifespan=lifespan)

# Conecta as rotas de imóveis (definidas em property_routes.py) na aplicação principal
app.include_router(property_router)
app.include_router(assistant_router)


# Rota simples de verificação de saúde (health check) para confirmar que a API está no ar
@app.get("/health")
def verificar_saude():
    return {"status": "Ok"}

