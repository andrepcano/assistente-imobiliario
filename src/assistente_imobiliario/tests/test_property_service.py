import pytest
from assistente_imobiliario.database import property_repository
from assistente_imobiliario.models.property import Property
from assistente_imobiliario.services.property_service import (
    _validacao_imovel,
    atualizar_imovel,
    buscar_imovel_por_id,
    cadastrar_imovel,
    listar_imoveis,
    remover_imovel,
)


def test_validar_imovel_limpa_espacos():
    prop = Property(
        id=None,
        title="  Triplex de Luxo  ",
        address="  Guaruja  ",
        price=4000000,
        bedrooms=6,
    )
    resultado = _validacao_imovel(prop)
    assert resultado.title == "Triplex de Luxo"
    assert resultado.address == "Guaruja"
    assert resultado.price == 4000000.0
    assert isinstance(resultado.price, float)


def test_validar_imovel_rejeita_titulo_vazio():
    prop = Property(
        id=None,
        title="   ",
        address="Santos",
        price=500000,
        bedrooms=3,
    )
    with pytest.raises(ValueError):
        _validacao_imovel(prop)


def test_validar_imovel_rejeita_endereco_vazio():
    prop = Property(
        id=None,
        title="Apartamento",
        address="   ",
        price=500000,
        bedrooms=2,
    )
    with pytest.raises(ValueError):
        _validacao_imovel(prop)


def test_validar_imovel_rejeita_preco_invalido():
    prop = Property(
        id=None,
        title="Apartamento",
        address="Santos",
        price=0,
        bedrooms=2,
    )
    with pytest.raises(ValueError):
        _validacao_imovel(prop)


def test_validar_imovel_rejeita_quartos_negativos():
    prop = Property(
        id=None,
        title="Apartamento",
        address="Santos",
        price=500000,
        bedrooms=-1,
    )
    with pytest.raises(ValueError):
        _validacao_imovel(prop)


def test_buscar_imovel_rejeita_id_invalido():
    # A validacao acontece antes de consultar o banco, entao nao precisa de mock
    with pytest.raises(ValueError):
        buscar_imovel_por_id(0)


def test_remover_imovel_rejeita_id_invalido():
    # IDs negativos ou zero devem falhar antes de chamar o repository
    with pytest.raises(ValueError):
        remover_imovel(-1)


def test_atualizar_imovel_rejeita_id_invalido():
    prop = Property(
        id=None,
        title="Apartamento",
        address="Santos",
        price=500000,
        bedrooms=2,
    )
    # Mesmo com um imovel valido, o ID <= 0 deve barrar a atualizacao
    with pytest.raises(ValueError):
        atualizar_imovel(0, prop)


def test_cadastrar_imovel_chama_repository(monkeypatch):
    # Funcao dublê que finge ser o banco devolvendo o imovel com ID
    def fake_criar_imovel(prop):
        prop.id = 1
        return prop

    # Troca a funcao real do repository pela dublê só durante este teste
    monkeypatch.setattr(property_repository, "criar_imovel", fake_criar_imovel)

    prop = Property(
        id=None,
        title="  Casa  ",
        address="Santos",
        price=300000,
        bedrooms=3,
    )
    # O service valida/limpa os dados e chama fake_criar_imovel no lugar do banco
    resultado = cadastrar_imovel(prop)

    assert resultado.id == 1
    assert resultado.title == "Casa"


def test_listar_imoveis_retorna_lista(monkeypatch):
    prop_falsos = [
        Property(id=1, title="Apartamento 3 Suítes", address="São Paulo", price=3000000.00, bedrooms=3),
        Property(id=1, title="Apartamento 6 Suítes", address="Ibirapuera", price=7000000.00, bedrooms=6),
    ]

    def fake_listar_imoveis():
        return prop_falsos

    monkeypatch.setattr(property_repository, "listar_imoveis", fake_listar_imoveis)

    resultado = listar_imoveis()
    assert len(resultado) == 2
    assert resultado[0].title == "Apartamento 3 Suítes"