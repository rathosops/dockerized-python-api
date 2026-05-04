# =============================================================================
# Stage 1: builder — instala dependências sem cache no final
# =============================================================================
FROM python:3.12-slim AS builder

WORKDIR /build

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir --prefix=/install -r requirements.txt

# =============================================================================
# Stage 2: runtime — imagem final mínima
# =============================================================================
FROM python:3.12-slim AS runtime

LABEL maintainer="Gruvbox House <contato@gruvboxhouse.com.br>"
LABEL org.opencontainers.image.title="dockerized-python-api"
LABEL org.opencontainers.image.description="FastAPI + PostgreSQL — projeto DevOps"

# Dependências de runtime apenas (libpq para psycopg2)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Usuário não-root
RUN groupadd -r appuser && useradd -r -g appuser -d /app -s /sbin/nologin appuser

WORKDIR /app

# Copia pacotes instalados do builder
COPY --from=builder /install /usr/local

# Copia código da aplicação
COPY --chown=appuser:appuser app/ ./app/

# Variáveis de ambiente que não contêm segredos
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

EXPOSE 8000

USER appuser

HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
