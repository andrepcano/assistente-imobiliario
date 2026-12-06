from pydantic import BaseModel, ConfigDict


# Schema de entrada: define o JSON que o cliente envia ao cadastrar/atualizar um imóvel.
# Não tem "id" porque quem gera o identificador é o PostgreSQL.
class PropertyInput(BaseModel):
    title: str
    address: str
    price: float
    bedrooms: int


# Schema de saída: define o JSON que a API devolve ao cliente.
# Herda de PropertyInput para reaproveitar os 4 campos acima e adiciona o "id".
class PropertyResponse(PropertyInput):
    id: int

    # Permite que o Pydantic leia atributos de objetos Python (ex.: dataclass Property),
    # e não apenas dicionários (dict), ao converter para JSON.
    model_config = ConfigDict(from_attributes=True)
