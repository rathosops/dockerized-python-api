"""Configurações centralizadas da aplicação.

Todas as variáveis de ambiente são lidas aqui via pydantic-settings.
Nunca importe variáveis de ambiente diretamente em outros módulos —
importe sempre o objeto ``settings`` deste módulo (DRY).
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações carregadas de variáveis de ambiente ou arquivo .env.

    Attributes:
        app_version: Versão semântica da aplicação, exibida em /version.
        log_level:   Nível de log do Python (DEBUG, INFO, WARNING, ERROR).
        database_url: URL de conexão PostgreSQL no formato SQLAlchemy.
    """

    app_version: str = "1.0.0"
    log_level: str = "INFO"
    database_url: str  # obrigatório — sem default intencional

    # Lê o arquivo .env se presente; variáveis do ambiente têm precedência.
    # ``extra="ignore"`` evita ValidationError para vars não declaradas aqui.
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


# Instância singleton — importada pelos demais módulos.
settings = Settings()
