"""Schemas Pydantic para validação de entrada e serialização de saída.

Separação intencional entre modelos ORM (``app.models``) e schemas de API:
- Evita expor colunas internas acidentalmente.
- Permite validação e documentação OpenAPI automática.
"""

from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    """Payload esperado no corpo de POST /users/.

    Attributes:
        name:  Nome do usuário (obrigatório, sem valor default).
        email: E-mail validado por ``EmailStr`` — rejeita formatos inválidos.
    """

    name: str
    email: EmailStr


class UserOut(BaseModel):
    """Representação pública de um usuário retornada pela API.

    Attributes:
        id:    Identificador único gerado pelo banco.
        name:  Nome do usuário.
        email: E-mail do usuário.

    Note:
        ``from_attributes=True`` permite instanciar a partir de objetos ORM
        (ex.: ``UserOut.model_validate(user_orm_instance)``).
    """

    id: int
    name: str
    email: str

    model_config = {"from_attributes": True}