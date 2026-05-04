import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import Base, engine
from app.logging_config import setup_logging
from app.routers import users

setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("startup", extra={"version": settings.app_version})
    Base.metadata.create_all(bind=engine)
    yield
    logger.info("shutdown")


app = FastAPI(
    title="Dockerized Python API",
    version=settings.app_version,
    lifespan=lifespan,
)

app.include_router(users.router)


@app.get("/health", tags=["ops"])
def health() -> JSONResponse:
    return JSONResponse({"status": "ok"})


@app.get("/version", tags=["ops"])
def version() -> JSONResponse:
    return JSONResponse({"version": settings.app_version})
