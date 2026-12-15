from fastapi.testclient import TestClient
from assistente_imobiliario.main import app
from assistente_imobiliario.services import assistant_service

# Cliente HTTP em memória ligado direto na app FastAPI (sem precisar subir uvicorn nem Docker)
client = TestClient(app)


def test_ask_property_assistant_retorna_200(monkeypatch):
    def fake_perguntar_assistente(pergunta):
        assert pergunta == "Quais apartamentos têm 2 quartos?"
        return "Temos o Apartamento Centro com 2 quartos."

    monkeypatch.setattr(assistant_service, "perguntar_assistente", fake_perguntar_assistente)

    response = client.post(
        "/property-assistant/ask",
        json={"question": "Quais apartamentos têm 2 quartos?"},
    )

    assert response.status_code == 200
    assert response.json() == {"answer": "Temos o Apartamento Centro com 2 quartos."}


def test_ask_property_assistant_retorna_400_quando_value_error(monkeypatch):
    def fake_perguntar_assistente(pergunta):
        raise ValueError("A pergunta não pode ser vazia")

    monkeypatch.setattr(assistant_service, "perguntar_assistente", fake_perguntar_assistente)

    response = client.post(
        "/property-assistant/ask",
        json={"question": "   "},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "A pergunta não pode ser vazia"}


def test_ask_property_assistant_retorna_500_quando_runtime_error(monkeypatch):
    def fake_perguntar_assistente(pergunta):
        raise RuntimeError("GROQ_API_KEY não configurada")

    monkeypatch.setattr(assistant_service, "perguntar_assistente", fake_perguntar_assistente)

    response = client.post(
        "/property-assistant/ask",
        json={"question": "Quais imóveis você tem?"},
    )

    assert response.status_code == 500
    assert response.json() == {"detail": "GROQ_API_KEY não configurada"}
