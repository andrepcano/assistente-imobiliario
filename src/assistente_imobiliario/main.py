from fastapi import FastAPI
from .api.property_routes import router as property_router
from .api.assistant_routes import router as assistant_router

# Comando para subir a API no Git Bash:
# PYTHONPATH=src uvicorn assistente_imobiliario.main:app --reload

# Cria a instância principal da aplicação FastAPI ("recepção" da API)
app = FastAPI(title="API de Imoveis")

# Conecta as rotas de imóveis (definidas em property_routes.py) na aplicação principal
app.include_router(property_router)
app.include_router(assistant_router)


# Rota simples de verificação de saúde (health check) para confirmar que a API está no ar
@app.get("/health")
def verificar_saude():
    return {"status": "Ok"}

