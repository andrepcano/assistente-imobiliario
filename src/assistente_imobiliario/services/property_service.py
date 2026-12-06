from ..models.property import Property
from ..database import property_repository


def _validacao_imovel(prop: Property) -> Property:
    title = prop.title.strip()
    address = prop.address.strip()
    price = (prop.price)
    bedrooms = prop.bedrooms

    if not title:
        raise ValueError("O Título do imovel nao pode ser vazio")
    if not address:
        raise ValueError("O endereço não pode ser vazio")
    if price <= 0:
        raise ValueError("O preço tem que ser maior que zero")
    if bedrooms < 0:
        raise ValueError("Os quartos não pódem ser negativos")

    return Property(
        id=prop.id,
        title=title,
        address=address, 
        price=float(price), 
        bedrooms=bedrooms
    )


def cadastrar_imovel(prop: Property) -> Property:
    clean_prop = _validacao_imovel(prop)
    return property_repository.criar_imovel(clean_prop)


def listar_imoveis() -> list[Property]:
    return property_repository.listar_imoveis()


def buscar_imovel_por_id(property_id: int) -> Property | None:
    if property_id <= 0:
        raise ValueError("O id tem que ser maior que zero")
    return property_repository.buscar_por_id(property_id)


def atualizar_imovel(property_id: int, prop: Property) -> Property | None:
    if property_id <= 0:
        raise ValueError("O id tem que ser maior que zero")
    clean_prop =_validacao_imovel(prop)
    return property_repository.atualizar_por_id(property_id, clean_prop)


def remover_imovel(property_id: int) -> bool:
    if property_id <= 0:
        raise ValueError("O id tem que ser maior que zero")
    return property_repository.remover_por_id(property_id)    