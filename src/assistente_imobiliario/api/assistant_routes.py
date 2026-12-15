from fastapi import APIRouter, HTTPException, status
from ..services import assistant_service
from .assistant_schemas import PropertyAnswerResponse, PropertyQuestionInput

router = APIRouter(prefix="/property-assistant", tags=["Property Assistant"])

@router.post("/ask", response_model=PropertyAnswerResponse)
def ask_property_assistant(dados: PropertyQuestionInput):
    try:
        resposta = assistant_service.perguntar_assistente(dados.question)
        return {"answer": resposta}
    except ValueError as erro:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(erro))
    except RuntimeError as erro:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(erro))
    