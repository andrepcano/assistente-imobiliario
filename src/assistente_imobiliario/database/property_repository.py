from ..models.property import Property
from .connection import criar_conexao


def criar_imovel(prop: Property) -> Property:
    # %s são marcadores seguros (evitam SQL Injection); RETURNING id devolve o ID gerado pelo banco
    sql = """
    INSERT INTO properties (title, address, price, bedrooms)
    VALUES (%s, %s, %s, %s)
    RETURNING id;
    """

    with criar_conexao() as conn:  # abre a conexão; faz commit automático ao sair ou rollback se der erro
        with conn.cursor() as cur:  # cria o cursor ("mensageiro") para executar o SQL
            cur.execute(sql, (prop.title, prop.address, prop.price, prop.bedrooms))  # envia os valores separados da query
            linha = cur.fetchone()  # pega a única linha retornada pelo RETURNING id (ex.: (1,))
            novo_id = linha[0]  # extrai o primeiro (e único) valor da tupla

    return Property(id=novo_id, title=prop.title, address=prop.address, price=prop.price, bedrooms=prop.bedrooms)


def listar_imoveis() -> list[Property]:
    # seleciona apenas as colunas usadas em Property (evita SELECT *) e ordena pelo id
    sql = """
    SELECT id, title, address, price, bedrooms
    FROM properties
    ORDER BY id;
    """

    with criar_conexao() as conn:  # fecha a conexão automaticamente ao terminar o bloco
        with conn.cursor() as cur:
            cur.execute(sql)
            linhas = cur.fetchall()  # busca todas as linhas como uma lista de tuplas (ou [] se vazia)

    # converte cada tupla crua do banco em um objeto Property (fora do with para não segurar a conexão)
    propertys: list[Property] = []
    for linha in linhas:
        property_id, title, address, price, bedrooms = linha  # desempacota a tupla na mesma ordem do SELECT
        propertys.append(
            Property(
                id=property_id,
                title=title,
                address=address,
                price=float(price),  # NUMERIC do PostgreSQL chega como Decimal; convertemos para float
                bedrooms=bedrooms,
            )
        )
    return propertys


def buscar_por_id(property_id: int) -> Property | None:
    # "%s" para variável
    sql = """
    SELECT id, title, address, price, bedrooms
    FROM properties
    WHERE id = %s
    """

    with criar_conexao() as conn:  
        with conn.cursor() as cur:
            cur.execute(sql, (property_id,))
            linha = cur.fetchone()  # "fetchone" pois quer puxar a linha do id, não tudo

    if linha is None:
        return None

    property_id, title, address, price, bedrooms = linha
    return Property(
        id=property_id,
        title=title,
        address=address,
        price=float(price), 
        bedrooms=bedrooms,
    )


def remover_por_id(property_id: int) -> bool: # retorna BOOL pq se achar retorna TRUE e se n FALSE
    sql = """
    DELETE 
    FROM properties
    WHERE id = %s
    """

    with criar_conexao() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (property_id,))
            apagados = cur.rowcount # retorna um inteiro das linhas afetadas

    return apagados > 0


def atualizar_por_id(property_id: int, prop: Property) -> Property | None:
    # nao coloca o ID pois nunca se altera sendo chave primaria
    sql = """
        UPDATE properties
        SET title = %s, address = %s, price = %s, bedrooms = %s
        WHERE id = %s
        RETURNING id, title, address, price, bedrooms 
        """

    with criar_conexao() as conn:
        with conn.cursor() as cur:  
            cur.execute(sql, (prop.title, prop.address, prop.price, prop.bedrooms, property_id))  
            linha = cur.fetchone() 

    if linha is None:
        return None

    property_id, title, address, price, bedrooms = linha
    return Property(
        id=property_id,
        title=title,
        address=address, 
        price=float(price), 
        bedrooms=bedrooms
        )





