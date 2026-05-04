"""Camada de acesso ao banco de dados.

Expõe:
- ``engine``      — conexão singleton com PostgreSQL.
- ``Base``        — classe base declarativa para os modelos SQLAlchemy.
- ``get_db()``    — dependência FastAPI que fornece e fecha sessões com segurança.
"""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------
# ``pool_pre_ping=True`` envia um SELECT 1 antes de cada checkout do pool,
# descartando conexões mortas (ex.: postgres reiniciado) antes de usá-las.
# pool_size=5 / max_overflow=10 → até 15 conexões simultâneas por worker.
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
)

# ---------------------------------------------------------------------------
# Fábrica de sessões
# ---------------------------------------------------------------------------
# autocommit=False → transações explícitas (commit/rollback no código).
# autoflush=False  → evita flushes automáticos que podem gerar erros ocultos.
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


class Base(DeclarativeBase):
    """Classe base para todos os modelos ORM do projeto."""


def get_db() -> Generator[Session, None, None]:
    """Dependência FastAPI que gerencia o ciclo de vida da sessão DB.

    Yields:
        Session: Sessão SQLAlchemy ativa para a requisição atual.

    Note:
        O bloco ``finally`` garante que a sessão seja fechada mesmo em caso
        de exceção, devolvendo a conexão ao pool corretamente.
    """
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()