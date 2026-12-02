from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration read from environment variables, or from a local .env file in development."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str
    """SQLAlchemy URL, e.g. postgresql+psycopg://user:password@host:5432/dbname"""


def get_settings() -> Settings:
    # Values come from the environment at runtime, not from the code.
    return Settings()  # type: ignore[call-arg]
