"""Router de usuários — GET /users e POST /users.

Responsabilidade única (SRP): apenas operações CRUD sobre ``User``.
Validação de entrada é delegada ao Pydantic (``UserCreate``).
Tratamento de conflito de e-mail usa early-return via HTTPException.
"""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import UserCreate, UserOut

router = APIRouter(prefix="/users", tags=["users"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=list[UserOut], summary="Lista todos os usuários")
def list_users(db: Annotated[Session, Depends(get_db)]) -> list[User]:
    """Retorna todos os usuários cadastrados.

    Args:
        db: Sessão de banco injetada pelo FastAPI via ``get_db``.

    Returns:
        Lista de instâncias ``User`` (pode ser vazia).
    """
    users: list[User] = db.query(User).all()
    logger.info("list_users", extra={"count": len(users)})
    return users


@router.post(
    "/",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    summary="Cria um novo usuário",
)
def create_user(
    payload: UserCreate,
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """Cria e persiste um novo usuário.

    Args:
        payload: Dados validados pelo Pydantic (``UserCreate``).
        db:      Sessão de banco injetada pelo FastAPI.

    Returns:
        Instância ``User`` recém-criada com ``id`` preenchido.

    Raises:
        HTTPException 409: E-mail já cadastrado (violação de UNIQUE).
    """
    user = User(name=payload.name, email=payload.email)
    db.add(user)

    try:
        db.commit()
        db.refresh(user)  # preenche id e outros defaults gerados pelo banco
    except IntegrityError:
        # Early-return: e-mail duplicado — não propaga o erro de banco bruto
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="E-mail já cadastrado.",
        )

    logger.info("user_created", extra={"user_id": user.id, "email": user.email})
    return user