from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from vocab_api.config import get_settings


class Base(DeclarativeBase):
    """Parent class of all models. Its metadata lists every table, for Alembic."""


# The engine holds the connection pool. Created once, shared by the whole app.
engine = create_engine(get_settings().database_url)

# Factory for sessions: one session per unit of work (typically per HTTP request).
SessionLocal = sessionmaker(bind=engine)
