"""Modelos ORM do banco de dados.

Cada classe mapeia uma tabela PostgreSQL via SQLAlchemy 2.x (estilo ``Mapped``).
Novos modelos devem herdar de ``Base`` (importado de ``app.database``).
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class User(Base):
    """Representa um usuário da aplicação.

    Attributes:
        id:    Chave primária auto-incrementada.
        name:  Nome de exibição do usuário (máx. 120 caracteres).
        email: Endereço de e-mail único (máx. 254 conforme RFC 5321).
    """

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    # unique=True garante integridade no banco; index melhora lookup por email
    email: Mapped[str] = mapped_column(
        String(254), unique=True, nullable=False, index=True
    )