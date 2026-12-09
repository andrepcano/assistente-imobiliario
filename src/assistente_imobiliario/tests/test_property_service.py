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


def test_buscar_imovel_por_id_retorna_imovel(monkeypatch):
    # Imovel falso que simula o registro retornado pelo banco de dados
    prop_falso = Property(
        id=1,
        title="Apartamento 3 Suítes",
        address="São Paulo",
        price=3000000.0,
        bedrooms=3,
    )

    # Dublê do repository: confere se o ID foi repassado certo e devolve o imovel falso
    def fake_buscar_por_id(property_id):
        assert property_id == 1
        return prop_falso

    # Substitui a funcao real do repository pela dublê apenas durante este teste
    monkeypatch.setattr(property_repository, "buscar_por_id", fake_buscar_por_id)

    # Executa a funcao real do service (que vai chamar nossa dublê no lugar do banco)
    resultado = buscar_imovel_por_id(1)

    # Verifica se o service devolveu o imovel encontrado sem alterar os dados
    assert resultado is not None
    assert resultado.id == 1
    assert resultado.title == "Apartamento 3 Suítes"


def test_buscar_imovel_por_id_retorna_none_quando_nao_encontra(monkeypatch):
    # Dublê que simula um ID inexistente no banco (SELECT sem resultado -> None)
    def fake_buscar_por_id(property_id):
        assert property_id == 999
        return None

    monkeypatch.setattr(property_repository, "buscar_por_id", fake_buscar_por_id)

    resultado = buscar_imovel_por_id(999)

    # Em Python usamos "is None" (e nao "== None") porque None e um objeto unico
    assert resultado is None


def test_atualizar_imovel_limpa_dados_e_chama_repository(monkeypatch):
    # Dublê que recebe os 2 parametros enviados pelo service (id e imovel ja limpo)
    def fake_atualizar_por_id(property_id, prop):
        assert property_id == 1
        # Confirma que _validacao_imovel limpou espacos e converteu price antes do banco
        assert prop.title == "Casa Reformada"
        assert prop.address == "Santos"
        assert isinstance(prop.price, float)
        # Simula o banco devolvendo o registro atualizado com o ID preenchido
        prop.id = property_id
        return prop

    # Troca a funcao real de atualizacao pela dublê so durante este teste
    monkeypatch.setattr(property_repository, "atualizar_por_id", fake_atualizar_por_id)

    # Dados propositalmente com espacos extras e preco inteiro para testar a limpeza
    prop = Property(
        id=None,
        title="  Casa Reformada  ",
        address="  Santos  ",
        price=450000,
        bedrooms=3,
    )
    resultado = atualizar_imovel(1, prop)

    # Confirma que o retorno final do service vem preenchido e limpo
    assert resultado is not None
    assert resultado.id == 1
    assert resultado.title == "Casa Reformada"
    assert resultado.address == "Santos"
    assert resultado.price == 450000.0


def test_atualizar_imovel_retorna_none_quando_nao_encontra(monkeypatch):
    # Dublê que simula o UPDATE nao encontrando nenhuma linha para o ID 999
    def fake_atualizar_por_id(property_id, prop):
        assert property_id == 999
        return None

    monkeypatch.setattr(property_repository, "atualizar_por_id", fake_atualizar_por_id)

    # Envia dados validos para passar pela validacao e chegar ate o repository
    prop = Property(
        id=None,
        title="Casa Reformada",
        address="Santos",
        price=450000,
        bedrooms=3,
    )
    resultado = atualizar_imovel(999, prop)

    # None e o sinal que a rota da API usa para responder 404 Not Found
    assert resultado is None


def test_remover_imovel_retorna_true_quando_remove(monkeypatch):
    def fake_remover_por_id(property_id):
        assert property_id == 1
        return True

    monkeypatch.setattr(property_repository, "remover_por_id", fake_remover_por_id)

    resultado = remover_imovel(1)

    assert resultado is True


def test_remover_imovel_retorna_false_quando_nao_encontra(monkeypatch):
    def fake_remover_por_id(property_id):
        assert property_id == 999
        return False

    monkeypatch.setattr(property_repository, "remover_por_id", fake_remover_por_id)

    resultado = remover_imovel(999)

    assert resultado is False