from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session

from vocab_api.config import get_settings


class Base(DeclarativeBase):
    """Parent class of all models. Its metadata lists every table, for Alembic."""


@lru_cache
def get_engine() -> Engine:
    """The engine holds the connection pool. Created on first use, then shared.

    Lazy creation lets tests point DATABASE_URL to the test database before any connection.
    """
    return create_engine(get_settings().database_url)


def get_session() -> Iterator[Session]:
    """FastAPI dependency: one database session per HTTP request, closed afterwards."""
    with Session(get_engine()) as session:
        yield session
