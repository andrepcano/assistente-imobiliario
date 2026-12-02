from dataclasses import dataclass # recurso que transforma uma classe em uma estrutura própria para guardar dados.

@dataclass # “a classe abaixo será usada principalmente para armazenar informações”.
class Property: # Cria uma classe chamada Property. Ela representa um imóvel dentro do sistema.
    # Campos da tabela do banco de dados
    id: int | None  # None = pode começar sem identificação
    title: str
    address: str
    price: float
    bedrooms: int
