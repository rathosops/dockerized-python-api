"""Configuração de logging estruturado em JSON.

Centraliza o setup de logging para que todos os módulos da aplicação
emitam logs no mesmo formato — sem duplicar configuração (DRY).

Uso::

    from app.logging_config import setup_logging
    setup_logging()          # chamar uma única vez no ponto de entrada
"""

import logging
import sys

from pythonjsonlogger.json import JsonFormatter

from app.config import settings


def setup_logging() -> None:
    """Configura o logger raiz para emitir linhas JSON no stdout.

    Formato de cada linha::

        {"asctime": "...", "name": "...", "levelname": "INFO", "message": "..."}

    Note:
        - Logs vão para stdout (não stderr) para serem capturados pelo Docker
          via ``docker logs`` / driver json-file sem mistura com erros do SO.
        - Loggers de terceiros (uvicorn, sqlalchemy) são ajustados para
          reduzir ruído em produção.
    """
    formatter = JsonFormatter(
        fmt="%(asctime)s %(name)s %(levelname)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )

    # stdout em vez de stderr → Docker captura via json-file driver corretamente
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root = logging.getLogger()
    root.setLevel(settings.log_level.upper())
    # Remove handlers pré-existentes para evitar duplicação ao recarregar
    root.handlers = [handler]

    # Silencia logs de acesso do uvicorn (muito verbosos em produção)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    # Mantém erros do uvicorn visíveis
    logging.getLogger("uvicorn.error").setLevel(logging.ERROR)
    # SQLAlchemy só loga queries em DEBUG — não poluir INFO
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)