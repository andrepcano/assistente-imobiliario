from .connection import criar_conexao  # importa a função que abre a conexão com o PostgreSQL


def criar_tabelas_property() -> None:  # define a função que cria a estrutura inicial do banco (não retorna valor)
    # guarda o comando SQL que será enviado ao PostgreSQL
    sql = """
        CREATE TABLE IF NOT EXISTS properties (  -- cria a tabela 'properties' apenas se ela ainda não existir
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,  -- identificador único gerado automaticamente pelo banco
            title VARCHAR(150) NOT NULL,  -- título do imóvel (texto de até 150 caracteres, obrigatório)
            address TEXT NOT NULL,  -- endereço do imóvel (texto sem limite fixo, obrigatório)
            price NUMERIC(12, 2) NOT NULL CHECK (price >= 0),  -- preço exato com 2 casas decimais, obrigatório e não negativo
            bedrooms INTEGER NOT NULL CHECK (bedrooms >= 0),  -- quantidade de quartos (inteiro, obrigatório e não negativo)
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()  -- data/hora de criação com fuso horário, preenchida automaticamente
        );
    """

    with criar_conexao() as conn:  # abre a conexão; faz commit automático ao terminar ou rollback se der erro
        with conn.cursor() as cur:  # cria o cursor ("mensageiro") que executa comandos SQL no banco
            cur.execute(sql)  # envia e executa o comando CREATE TABLE no PostgreSQL
