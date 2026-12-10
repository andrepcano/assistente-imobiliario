from dotenv import load_dotenv
import os


load_dotenv()

class Settings:
    host=os.getenv("POSTGRES_HOST")         # endereço onde o banco está acessível.
    port=int(os.getenv("POSTGRES_PORT", "5433"))    # porta de comunicação
    dbname=os.getenv("POSTGRES_DB")         # nome do banco de dados
    user=os.getenv("POSTGRES_USER")         # usuario do banco
    password=os.getenv("POSTGRES_PASSWORD") # senha do banco

settings = Settings()


