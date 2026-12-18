from fastapi.testclient import TestClient
from assistente_imobiliario import main as main_module


def test_lifespan_cria_tabelas_ao_iniciar(monkeypatch):
    chamado = False

    def fake_criar_tabelas():
        nonlocal chamado
        chamado = True

    monkeypatch.setattr(main_module, "criar_tabelas_property", fake_criar_tabelas)

    with TestClient(main_module.app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "Ok"}

    assert chamado is True
