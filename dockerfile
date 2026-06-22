# Imagem base leve com Python 3.11
FROM python:3.11-slim

# Metadados
LABEL maintainer="sistema-de-recomendacao"
LABEL description="API de recomendação musical com FastAPI"

# Diretório de trabalho dentro do container
WORKDIR /app

# Copia o arquivo de dependências primeiro (melhora cache de layers)
COPY requirements.txt .

# Instala dependências sem cache para manter a imagem menor
RUN pip install --no-cache-dir -r requirements.txt

# Copia todo o código e o dataset para dentro do container
COPY rest_api.py .
COPY base-de-dados-spotify.csv .

# Expõe a porta que a API vai escutar
EXPOSE 8000

# Variáveis de ambiente para o uvicorn
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Comando de inicialização da aplicação
CMD ["uvicorn", "rest_api:app", "--host", "0.0.0.0", "--port", "8000"]