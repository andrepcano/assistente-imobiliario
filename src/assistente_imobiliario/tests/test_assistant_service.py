from types import SimpleNamespace
import pytest
from assistente_imobiliario.models.property import Property
from assistente_imobiliario.services import assistant_service, property_service
from assistente_imobiliario.services.assistant_service import (
    _formatar_imoveis,
    perguntar_assistente,
)


def test_formatar_imoveis_lista_vazia():
    assert _formatar_imoveis([]) == "Nenhum imóvel cadastrado no momento."


def test_formatar_imoveis_com_itens():
    imoveis = [
        Property(
            id=1,
            title="Apartamento Centro",
            address="Av. Paulista, 1000",
            price=450000.0,
            bedrooms=2,
        ),
    ]
    resultado = _formatar_imoveis(imoveis)

    assert "ID 1: Apartamento Centro" in resultado
    assert "Av. Paulista, 1000" in resultado
    assert "R$ 450000.00" in resultado
    assert "Quartos: 2" in resultado


def test_perguntar_assistente_rejeita_pergunta_vazia():
    # A validação acontece antes de consultar o banco ou a Groq, então não precisa de mock
    with pytest.raises(ValueError):
        perguntar_assistente("   ")


def test_perguntar_assistente_sem_api_key_lanca_erro(monkeypatch):
    # Simula ambiente sem GROQ_API_KEY apenas durante este teste
    monkeypatch.setattr(assistant_service.settings, "ai_api_key", None)

    with pytest.raises(RuntimeError):
        perguntar_assistente("Quais imóveis você tem disponíveis?")


def test_perguntar_assistente_caminho_feliz(monkeypatch):
    # Garante chave falsa para o teste rodar offline (inclusive no GitHub Actions sem .env)
    monkeypatch.setattr(assistant_service.settings, "ai_api_key", "chave-falsa")

    # Dublê do property_service para não precisar do PostgreSQL rodando
    imoveis_falsos = [
        Property(
            id=1,
            title="Apartamento Centro",
            address="Av. Paulista, 1000",
            price=450000.0,
            bedrooms=2,
        ),
    ]
    monkeypatch.setattr(property_service, "listar_imoveis", lambda: imoveis_falsos)

    # Dublê do cliente Groq que imita client.chat.completions.create(...) sem ir à internet
    class FakeGroq:
        def __init__(self, api_key):
            assert api_key == "chave-falsa"
            self.chat = SimpleNamespace(
                completions=SimpleNamespace(create=self._fake_create)
            )

        def _fake_create(self, model, messages):
            assert "Apartamento Centro" in messages[0]["content"]
            assert messages[1]["content"] == "Tem apartamento de 2 quartos?"
            return SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message=SimpleNamespace(
                            content="Sim, temos o Apartamento Centro com 2 quartos!"
                        )
                    )
                ]
            )

    monkeypatch.setattr(assistant_service, "Groq", FakeGroq)

    resposta = perguntar_assistente("  Tem apartamento de 2 quartos?  ")
    assert resposta == "Sim, temos o Apartamento Centro com 2 quartos!"
