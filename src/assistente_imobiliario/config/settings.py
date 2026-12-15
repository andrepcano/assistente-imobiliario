from dotenv import load_dotenv
import os


load_dotenv()

class Settings:
    host=os.getenv("POSTGRES_HOST")         # endereço onde o banco está acessível.
    port=int(os.getenv("POSTGRES_PORT", "5433"))    # porta de comunicação
    dbname=os.getenv("POSTGRES_DB")         # nome do banco de dados
    user=os.getenv("POSTGRES_USER")         # usuario do banco
    password=os.getenv("POSTGRES_PASSWORD") # senha do banco

    # Configurações de IA (Groq)
    ai_api_key = os.getenv("GROQ_API_KEY")
    ai_model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

settings = Settings()


