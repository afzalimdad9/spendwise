
"""
Application configuration.

Loads environment-specific settings using Pydantic Settings.
Secrets and infrastructure configuration must not be hardcoded.
"""

from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    """Centralized application configuration."""

    app_name: str = "SpendWise API"
    app_env: str = "development"

    postgres_db: str = "spendwise"
    postgres_user: str = "spendwise_user"
    postgres_password: SecretStr
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    model_config = SettingsConfigDict(
        env_file="../.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def database_url(self) -> URL:
        """
        Construct a PostgreSQL connection URL.

        SQLAlchemy URL.create safely handles special characters
        in credentials without manual URL encoding.
        """
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )


@lru_cache
def get_settings() -> Settings:
    """
    Return a cached application settings instance.

    Caching avoids repeatedly loading configuration
    throughout the application's lifecycle.
    """
    return Settings()
