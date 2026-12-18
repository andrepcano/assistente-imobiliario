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


def buscar_imoveis(
    bedrooms: int | None = None,
    max_price: float | None = None,
    address: str | None = None,
) -> list[Property]:
    # Duas listas paralelas para montar o WHERE dinamicamente sem risco de SQL Injection:
    # - `condicoes`: guarda apenas os pedaços fixos do SQL com marcador `%s`
    # - `valores`: guarda os valores reais na mesma ordem dos `%s`
    condicoes: list[str] = []
    valores: list[object] = []

    # Usamos `is not None` (e não `if bedrooms:`) porque 0 quartos é um filtro válido (ex.: studio)
    if bedrooms is not None:
        condicoes.append("bedrooms >= %s")  # filtra imóveis com pelo menos essa quantidade de quartos
        valores.append(bedrooms)

    if max_price is not None:
        condicoes.append("price <= %s")  # filtra imóveis com preço até o valor máximo informado        
        valores.append(max_price)

    if address is not None:
        condicoes.append("address ILIKE %s")  # ILIKE no PostgreSQL ignora maiúsculas/minúsculas
        valores.append(f"%{address}%")  # os `%` permitem busca parcial (qualquer trecho do endereço)

    # Começa com a consulta base que seleciona as colunas da entidade Property
    sql = """
    SELECT id, title, address, price, bedrooms
    FROM properties
    """

    # Só adiciona a cláusula WHERE se pelo menos um filtro foi enviado
    if condicoes:
        sql += " WHERE " + " AND ".join(condicoes)  # une os filtros com AND (ex.: bedrooms >= %s AND price <= %s)

    # Mantém a ordenação previsível pelo ID
    sql += " ORDER BY id;"

    with criar_conexao() as conn:  # abre conexão e garante fechamento automático ao sair do bloco
        with conn.cursor() as cur:  # cria o cursor para enviar o comando SQL ao PostgreSQL
            cur.execute(sql, tuple(valores))  # envia o SQL e os valores separados (proteção contra SQL Injection)
            linhas = cur.fetchall()  # busca todas as linhas encontradas como lista de tuplas

    # Converte cada tupla vinda do banco em um objeto Property (fora do `with` para liberar a conexão rápido)
    imoveis: list[Property] = []
    for linha in linhas:
        property_id, title, addr, price, prop_bedrooms = linha
        imoveis.append(
            Property(
                id=property_id,
                title=title,
                address=addr,
                price=float(price),  # NUMERIC do PostgreSQL vem como Decimal; convertemos para float
                bedrooms=prop_bedrooms,
            )
        )
    return imoveis

