FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# PyTorch CPU uniquement (évite ~2 Go de dépendances CUDA)
RUN pip install --no-cache-dir --default-timeout=300 --retries 5 \
    torch --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .
RUN pip install --no-cache-dir --default-timeout=300 --retries 5 -r requirements.txt

COPY src/ ./src/
COPY scripts/ ./scripts/
COPY CODE-DE-LA-FAMILLE.pdf ./

RUN sed -i 's/\r$//' scripts/docker-entrypoint.sh && chmod +x scripts/docker-entrypoint.sh

ENV PYTHONUNBUFFERED=1 \
    EMBEDDING_MODEL=intfloat/multilingual-e5-large \
    HF_HOME=/app/data/huggingface

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=300s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=5)"

ENTRYPOINT ["bash", "scripts/docker-entrypoint.sh"]
