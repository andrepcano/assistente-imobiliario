from fastapi import APIRouter, HTTPException, status
from ..models.property import Property
from ..services import property_service
from .property_schemas import PropertyResponse, PropertyInput

# Cria um grupo de rotas ("departamento") para imóveis.
# prefix="/properties" faz todas as rotas abaixo começarem com /properties.
# tags=["Properties"] agrupa essas rotas juntas na documentação /docs.
router = APIRouter(prefix="/properties", tags=["Properties"])


# Registra a rota GET /properties/listar.
# Aceita filtros opcionais via query params (ex.: /properties/listar?bedrooms=2&max_price=500000&address=Moema).
# response_model=list[PropertyResponse] converte a lista de Property para JSON no formato do schema.
@router.get("/listar", response_model=list[PropertyResponse])
def listar(
    bedrooms: int | None = None,
    max_price: float | None = None,
    address: str | None = None,
):
    if bedrooms is None and max_price is None and address is None:
        return property_service.listar_imoveis()

    try:
        return property_service.buscar_imoveis(
            bedrooms=bedrooms,
            max_price=max_price,
            address=address,
        )
    except ValueError as erro:
        # Traduz erro de validação do serviço (ex.: quartos < 0 ou preço <= 0) para HTTP 400 (Bad Request)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(erro))


# Registra a rota POST /properties/adiciona_prop.
# status_code=201 (Created) indica que um novo recurso foi criado com sucesso.
# O parâmetro "dados: PropertyInput" faz o FastAPI ler e validar o JSON do corpo da requisição automaticamente.
@router.post("/adiciona_prop", response_model=PropertyResponse, status_code=status.HTTP_201_CREATED)
def cadastro(dados: PropertyInput):
    # Converte o schema da API (PropertyInput) na entidade interna do sistema (Property)
    prop = Property(
        id=None,
        title=dados.title,
        address=dados.address,
        price=dados.price,
        bedrooms=dados.bedrooms,
    )
    try:
        # Envia para a camada de serviço (valida regras de negócio e salva no banco)
        return property_service.cadastrar_imovel(prop)
    except ValueError as erro:
        # Traduz erro de validação do Python (ValueError) para erro HTTP 400 (Bad Request)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(erro))


# Registra a rota GET /properties/retorna_imovel_id/{property_id}.
# {property_id} é um Path Parameter: o FastAPI captura o número da URL e passa para a função.
@router.get("/retorna_imovel_id/{property_id}", response_model=PropertyResponse)
def buscar_por_id(property_id: int):
    try:
        prop = property_service.buscar_imovel_por_id(property_id)
    except ValueError as erro:
        # 400 (Bad Request): o ID informado é inválido (ex.: <= 0)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(erro))

    if prop is None:
        # 404 (Not Found): o ID é válido, mas não existe imóvel com esse ID no banco
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Imovel não encontrado")
    return prop


# Registra a rota PUT /properties/atualiza/{property_id}.
# Recebe os dois juntos: o ID pela URL (Path Parameter) e os novos dados no corpo JSON (PropertyInput).
@router.put("/atualiza/{property_id}", response_model=PropertyResponse)
def atualizar(property_id: int, dados: PropertyInput):
    prop = Property(
        id=property_id,
        title=dados.title,
        address=dados.address,
        price=dados.price,
        bedrooms=dados.bedrooms,
    )
    try:
        atualizado = property_service.atualizar_imovel(property_id, prop)
    except ValueError as erro:
        # 400 (Bad Request): ID ou algum campo enviado (título, endereço, preço, quartos) é inválido
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(erro))

    if atualizado is None:
        # 404 (Not Found): não existe imóvel com esse ID para atualizar
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Imovel não encontrado")
    return atualizado


# Registra a rota DELETE /properties/deleta/{property_id}.
# status_code=204 (No Content) indica que a remoção deu certo e não há corpo JSON na resposta.
@router.delete("/deleta/{property_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove(property_id: int):
    try:
        removido = property_service.remover_imovel(property_id)
    except ValueError as erro:
        # 400 (Bad Request): o ID informado é inválido (ex.: <= 0)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(erro))

    if not removido:
        # 404 (Not Found): o service retornou False porque o imóvel não existe no banco
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Imovel não encontrado")

