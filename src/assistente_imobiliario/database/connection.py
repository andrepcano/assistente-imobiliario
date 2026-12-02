import psycopg

from ..config.settings import settings

def criar_conexao():
    return psycopg.connect( # Fazendo conexão com o banco de dados
        host=settings.host, 
        port=settings.port,
        dbname=settings.dbname,
        user=settings.user,
        password=settings.password,
    )

