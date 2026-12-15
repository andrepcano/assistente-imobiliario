from groq import Groq
from ..config.settings import settings
from ..models.property import Property
from . import property_service


def _formatar_imoveis(props: list[Property]) -> str:
    if not props:
        return "Nenhum imóvel cadastrado no momento."

    linhas = []
    for prop in props:
        linhas.append(
            f"- ID {prop.id}: {prop.title} | Endereço: {prop.address} | Preço: R$ {prop.price:.2f} | Quartos: {prop.bedrooms}"
        )
    # .join() junta todos os textos da lista em uma única string, colocando o separador ("\n" = quebra de linha) entre cada item.
    return "\n".join(linhas)


def perguntar_assistente(pergunta: str) -> str:
    pergunta_limpa = pergunta.strip()
    if not pergunta_limpa:
        raise ValueError("A pergunta não pode ser vazia")

    if not settings.ai_api_key:
        raise RuntimeError("GROQ_API_KEY não configurada")

    imoveis = property_service.listar_imoveis()
    catalogo = _formatar_imoveis(imoveis)

    prompt_sistema = (
        "Você é um assistente imobiliário prestativo. "
        "Responda em português usando APENAS os imóveis listados abaixo. "
        "Se nenhum imóvel atender ao pedido do cliente, diga isso claramente sem inventar opções.\n\n"
        f"Imóveis disponíveis no catálogo:\n{catalogo}"
    )

    client = Groq(api_key=settings.ai_api_key)
    resposta = client.chat.completions.create(
        model=settings.ai_model,
        messages=[
            {"role": "system", "content": prompt_sistema},
            {"role": "user", "content": pergunta_limpa},
        ],
    )

    return resposta.choices[0].message.content or ""
