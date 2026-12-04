from ..models.property import Property
from .connection import criar_conexao

def criar_imovel(prop: Property) -> Property:
    sql = """
    INSERT INTO properties (title, address, price, bedrooms)
    VALUES (%s, %s, %s, %s)
    RETURNING id;
    """

    with criar_conexao() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (prop.title, prop.address, prop.price, prop.bedrooms))
            linha = cur.fetchone()
            novo_id = linha[0]

    return Property(id=novo_id, title=prop.title, address=prop.address, price=prop.price, bedrooms=prop.bedrooms)
