from fastapi.testclient import TestClient
from assistente_imobiliario.main import app
from assistente_imobiliario.models.property import Property
from assistente_imobiliario.services import property_service

# Cria um "cliente HTTP falso" ligado direto na nossa app FastAPI.
# Permite simular requisições GET/POST/PUT/DELETE em memória, sem subir uvicorn nem Docker.
client = TestClient(app)


# ==============================================================================
# GET /health — Verifica se a API está de pé
# ==============================================================================

def test_health_retorna_200():
    # Simula uma requisição GET para /health
    response = client.get("/health")

    # Confirma status 200 (OK) e o JSON exato devolvido pela rota em main.py
    assert response.status_code == 200
    assert response.json() == {"status": "Ok"}


# ==============================================================================
# GET /properties/listar — Lista todos os imóveis
# ==============================================================================

def test_imovel_retorna_200(monkeypatch):
    # Dublê do service: finge devolver 2 imóveis sem consultar o PostgreSQL
    def fake_listar_imoveis():
        return [
            Property(id=1, title="Apartamento 3 Suítes", address="São Paulo", price=3000000.00, bedrooms=3),
            Property(id=2, title="Apartamento 6 Suítes", address="Ibirapuera", price=7000000.00, bedrooms=6),
        ]

    # Substitui property_service.listar_imoveis pela dublê apenas durante este teste
    monkeypatch.setattr(property_service, "listar_imoveis", fake_listar_imoveis)

    # Faz a requisição HTTP simulada para a rota de listagem
    response = client.get("/properties/listar")

    # Confirma que a rota respondeu 200 e converteu os objetos Property para lista de JSON ([ {...}, {...} ])
    assert response.status_code == 200
    assert response.json() == [
        {"id": 1, "title": "Apartamento 3 Suítes", "address": "São Paulo", "price": 3000000.00, "bedrooms": 3},
        {"id": 2, "title": "Apartamento 6 Suítes", "address": "Ibirapuera", "price": 7000000.00, "bedrooms": 6},
    ]


def test_listar_imoveis_com_filtros_retorna_200(monkeypatch):
    def fake_buscar_imoveis(bedrooms=None, max_price=None, address=None):
        assert bedrooms == 3
        assert max_price == 3500000.0
        assert address == "Moema"
        return [
            Property(id=1, title="Apartamento 3 Suítes", address="Moema", price=3000000.0, bedrooms=3),
        ]

    monkeypatch.setattr(property_service, "buscar_imoveis", fake_buscar_imoveis)

    response = client.get("/properties/listar?bedrooms=3&max_price=3500000&address=Moema")

    assert response.status_code == 200
    assert response.json() == [
        {"id": 1, "title": "Apartamento 3 Suítes", "address": "Moema", "price": 3000000.0, "bedrooms": 3},
    ]


def test_listar_imoveis_com_filtro_invalido_retorna_400(monkeypatch):
    def fake_buscar_imoveis(bedrooms=None, max_price=None, address=None):
        raise ValueError("Os quartos não podem ser negativos")

    monkeypatch.setattr(property_service, "buscar_imoveis", fake_buscar_imoveis)

    response = client.get("/properties/listar?bedrooms=-1")

    assert response.status_code == 400
    assert response.json() == {"detail": "Os quartos não podem ser negativos"}


def test_listar_imoveis_com_tipo_invalido_retorna_422():
    # O FastAPI/Pydantic valida o tipo int antes de chamar o service -> HTTP 422
    response = client.get("/properties/listar?bedrooms=abc")

    assert response.status_code == 422


# ==============================================================================
# POST /properties/adiciona_prop — Cadastra um novo imóvel
# ==============================================================================

def test_cadastrar_imovel_retorna_201(monkeypatch):
    # Dublê do service: recebe o Property montado pela rota, finge salvar dando id=1 e devolve
    def fake_cadastrar_imovel(prop):
        prop.id = 1
        return prop

    monkeypatch.setattr(property_service, "cadastrar_imovel", fake_cadastrar_imovel)

    # Envia o JSON de entrada (PropertyInput: sem "id", porque quem gera o id é o banco)
    response = client.post(
        "/properties/adiciona_prop",
        json={
            "title": "Casa na Praia",
            "address": "Santos",
            "price": 850000.0,
            "bedrooms": 3,
        },
    )

    # 201 (Created) confirma criação com sucesso e o JSON de saída (PropertyResponse) agora vem com "id"
    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "title": "Casa na Praia",
        "address": "Santos",
        "price": 850000.0,
        "bedrooms": 3,
    }


def test_cadastrar_imovel_retorna_400_quando_service_rejeita(monkeypatch):
    # Dublê que simula o service recusando os dados por regra de negócio (lança ValueError)
    def fake_cadastrar_imovel(prop):
        raise ValueError("O preço tem que ser maior que zero")

    monkeypatch.setattr(property_service, "cadastrar_imovel", fake_cadastrar_imovel)

    response = client.post(
        "/properties/adiciona_prop",
        json={
            "title": "Casa na Praia",
            "address": "Santos",
            "price": 0,
            "bedrooms": 3,
        },
    )

    # Confirma que a rota capturou o ValueError e traduziu para HTTP 400 (Bad Request) com a mensagem em "detail"
    assert response.status_code == 400
    assert response.json() == {"detail": "O preço tem que ser maior que zero"}


def test_cadastrar_imovel_retorna_422_quando_json_invalido():
    # Não precisa de monkeypatch: o Pydantic barra o JSON incompleto ANTES da rota chamar o service
    # Aqui faltam os campos obrigatórios address, price e bedrooms
    response = client.post(
        "/properties/adiciona_prop",
        json={"title": "Casa Incompleta"},
    )

    # 422 (Unprocessable Entity) é o código padrão do FastAPI quando o formato/campos do JSON estão errados
    assert response.status_code == 422


# ==============================================================================
# GET /properties/retorna_imovel_id/{property_id} — Busca um imóvel pelo ID
# ==============================================================================

def test_buscar_imovel_por_id_retorna_200(monkeypatch):
    # Dublê que verifica se a rota leu o "1" da URL corretamente e devolve o imóvel encontrado
    def fake_buscar_imovel_por_id(property_id):
        assert property_id == 1
        return Property(
            id=1,
            title="Cobertura Duplex",
            address="Moema",
            price=2500000.0,
            bedrooms=4,
        )

    monkeypatch.setattr(property_service, "buscar_imovel_por_id", fake_buscar_imovel_por_id)

    response = client.get("/properties/retorna_imovel_id/1")

    # Confirma 200 (OK) e que o imóvel retornado virou JSON certinho
    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "title": "Cobertura Duplex",
        "address": "Moema",
        "price": 2500000.0,
        "bedrooms": 4,
    }


def test_buscar_imovel_por_id_retorna_400_quando_id_invalido(monkeypatch):
    # Dublê que simula o service rejeitando ID <= 0 com ValueError
    def fake_buscar_imovel_por_id(property_id):
        raise ValueError("O id tem que ser maior que zero")

    monkeypatch.setattr(property_service, "buscar_imovel_por_id", fake_buscar_imovel_por_id)

    response = client.get("/properties/retorna_imovel_id/0")

    # Confirma tradução de ValueError -> HTTP 400 (Bad Request)
    assert response.status_code == 400
    assert response.json() == {"detail": "O id tem que ser maior que zero"}


def test_buscar_imovel_por_id_retorna_404_quando_nao_encontra(monkeypatch):
    # Dublê que simula um ID que não existe no banco (service devolve None)
    def fake_buscar_imovel_por_id(property_id):
        assert property_id == 999
        return None

    monkeypatch.setattr(property_service, "buscar_imovel_por_id", fake_buscar_imovel_por_id)

    response = client.get("/properties/retorna_imovel_id/999")

    # Confirma que a rota transformou None em HTTP 404 (Not Found) com a mensagem esperada
    assert response.status_code == 404
    assert response.json() == {"detail": "Imovel não encontrado"}


# ==============================================================================
# PUT /properties/atualiza/{property_id} — Atualiza um imóvel existente
# ==============================================================================

def test_atualizar_imovel_retorna_200(monkeypatch):
    # Dublê que confere se o ID da URL (1) chegou junto com o Property e devolve o imóvel atualizado
    def fake_atualizar_imovel(property_id, prop):
        assert property_id == 1
        return prop

    monkeypatch.setattr(property_service, "atualizar_imovel", fake_atualizar_imovel)

    # PUT envia os dois: o ID na URL (/1) e os novos dados no corpo JSON
    response = client.put(
        "/properties/atualiza/1",
        json={
            "title": "Casa Reformada",
            "address": "Santos",
            "price": 950000.0,
            "bedrooms": 4,
        },
    )

    # Confirma 200 (OK) e o JSON atualizado já com o id=1
    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "title": "Casa Reformada",
        "address": "Santos",
        "price": 950000.0,
        "bedrooms": 4,
    }


def test_atualizar_imovel_retorna_400_quando_service_rejeita(monkeypatch):
    # Dublê que simula o service recusando um dado inválido (ex.: título só com espaços)
    def fake_atualizar_imovel(property_id, prop):
        raise ValueError("O Título do imovel nao pode ser vazio")

    monkeypatch.setattr(property_service, "atualizar_imovel", fake_atualizar_imovel)

    response = client.put(
        "/properties/atualiza/1",
        json={
            "title": "   ",
            "address": "Santos",
            "price": 950000.0,
            "bedrooms": 4,
        },
    )

    # Confirma tradução de ValueError -> HTTP 400 (Bad Request)
    assert response.status_code == 400
    assert response.json() == {"detail": "O Título do imovel nao pode ser vazio"}


def test_atualizar_imovel_retorna_404_quando_nao_encontra(monkeypatch):
    # Dublê que simula tentar atualizar um ID inexistente no banco (service devolve None)
    def fake_atualizar_imovel(property_id, prop):
        assert property_id == 999
        return None

    monkeypatch.setattr(property_service, "atualizar_imovel", fake_atualizar_imovel)

    response = client.put(
        "/properties/atualiza/999",
        json={
            "title": "Casa Reformada",
            "address": "Santos",
            "price": 950000.0,
            "bedrooms": 4,
        },
    )

    # Confirma que None virou HTTP 404 (Not Found)
    assert response.status_code == 404
    assert response.json() == {"detail": "Imovel não encontrado"}


# ==============================================================================
# DELETE /properties/deleta/{property_id} — Remove um imóvel pelo ID
# ==============================================================================

def test_remover_imovel_retorna_204(monkeypatch):
    # Dublê que simula remoção bem-sucedida (service devolve True)
    def fake_remover_imovel(property_id):
        assert property_id == 1
        return True

    monkeypatch.setattr(property_service, "remover_imovel", fake_remover_imovel)

    response = client.delete("/properties/deleta/1")

    # 204 (No Content) significa "apagou e não tem nada para devolver no corpo"
    # Por isso testamos response.content == b"" (vazio) em vez de response.json()
    assert response.status_code == 204
    assert response.content == b""


def test_remover_imovel_retorna_400_quando_id_invalido(monkeypatch):
    # Dublê que simula o service rejeitando ID <= 0
    def fake_remover_imovel(property_id):
        raise ValueError("O id tem que ser maior que zero")

    monkeypatch.setattr(property_service, "remover_imovel", fake_remover_imovel)

    response = client.delete("/properties/deleta/0")

    # Confirma tradução de ValueError -> HTTP 400 (Bad Request)
    assert response.status_code == 400
    assert response.json() == {"detail": "O id tem que ser maior que zero"}


def test_remover_imovel_retorna_404_quando_nao_encontra(monkeypatch):
    # Dublê que simula ID inexistente (service devolve False porque nenhuma linha foi apagada)
    def fake_remover_imovel(property_id):
        assert property_id == 999
        return False

    monkeypatch.setattr(property_service, "remover_imovel", fake_remover_imovel)

    response = client.delete("/properties/deleta/999")

    # Confirma que False virou HTTP 404 (Not Found)
    assert response.status_code == 404
    assert response.json() == {"detail": "Imovel não encontrado"}


