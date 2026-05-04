# dockerized-python-api

API REST em FastAPI + PostgreSQL containerizada para meus estudos de boas práticas de DevOps.

---

## Arquitetura

```
┌──────────────────────────────────────────────┐
│              app-network (bridge)            │
│                                              │
│  ┌──────────────┐      ┌─────────────────┐   │
│  │   api :8000  │──────│   db5432        │   │
│  │  (appuser)   │      │  postgres:16    │   │
│  └──────────────┘      └────────┬────────┘   │
│                                 │            │
└─────────────────────────────────┼────────────┘
                                  │
                          postgres_data (volume)
```

**Endpoints:**

| Método | Rota       | Descrição           |
|--------|------------|---------------------|
| GET    | /health    | Healthcheck da API  |
| GET    | /version   | Versão da aplicação |
| GET    | /users/    | Lista usuários      |
| POST   | /users/    | Cria usuário        |

---

## Como subir localmente

```bash
# 1. clone e entre no diretório
git clone <repo> && cd dockerized-python-api

# 2. copie o .env
cp .env.example .env

# 3. build + up
make build
make up

# 4. verifique
curl http://localhost:8000/health
```

Acesse a documentação interativa em `http://localhost:8000/docs`.

---

## Como rodar os testes

```bash
# localmente (sem Docker, usa SQLite em memória)
pip install -r requirements.txt
make test

# ou dentro do container (requer make up antes)
make test-docker
```

---

## Como acessar logs

```bash
# logs da API em tempo real
make logs

# logs do PostgreSQL
make logs-db

# ou filtrando por nível (os logs são JSON)
docker compose logs api | python3 -m json.tool | grep '"levelname": "ERROR"'
```

---

## Como destruir o ambiente

```bash
# para containers e remove volumes + imagem
make clean
```

---

## Scan de vulnerabilidades (Trivy)

```bash
# instale o Trivy (https://aquasecurity.github.io/trivy/)
make scan

# ou diretamente
trivy image --severity HIGH,CRITICAL dockerized-python-api:latest
```

---

## Boas práticas aplicadas no Dockerfile

| Prática | Detalhe |
|---|---|
| **Multi-stage build** | Stage `builder` instala deps; stage `runtime` copia apenas o necessário — sem `build-essential` na imagem final |
| **Usuário não-root** | `appuser` (UID/GID de sistema) — sem shell, sem home gravável |
| **Base `slim`** | `python:3.12-slim` reduz superfície de ataque vs imagem full |
| **`--no-cache-dir`** | Elimina cache do pip da camada final |
| **`--prefix=/install`** | Isola pacotes Python do sistema no builder para cópia limpa |
| **`PYTHONDONTWRITEBYTECODE=1`** | Evita `.pyc` em runtime |
| **`PYTHONUNBUFFERED=1`** | Logs fluem imediatamente para stdout |
| **`HEALTHCHECK`** | Docker reinicia o container automaticamente se `/health` falhar |
| **`--chown`** no COPY | Arquivos já pertencem ao `appuser` sem `RUN chown` extra |
| **`.dockerignore`** | Exclui `.env`, testes, cache e `.git` do contexto de build |
