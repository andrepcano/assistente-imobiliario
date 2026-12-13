# 1. Imagem base: Linux leve já com Python 3.14 instalado
FROM python:3.14-slim

# 2. Define a pasta de trabalho dentro do container (cria e entra em /app)
WORKDIR /app

# 3. Copia apenas o requirements.txt primeiro e instala as bibliotecas
#    (truque do cache: só reinstala se o requirements.txt mudar!)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Agora copia o código-fonte do projeto para dentro da imagem
COPY src/ ./src/

# 5. Configura o PYTHONPATH automaticamente dentro do container
ENV PYTHONPATH=src

# 6. Documenta a porta interna onde a API vai escutar
EXPOSE 8000

# 7. Comando executado automaticamente quando o container é iniciado
CMD ["uvicorn", "assistente_imobiliario.main:app", "--host", "0.0.0.0", "--port", "8000"]
