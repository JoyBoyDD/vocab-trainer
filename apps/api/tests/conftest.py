"""Shared test fixtures. Integration tests run against a real PostgreSQL test database."""

import os
import re
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, make_url, text

from vocab_api.clock import get_today
from vocab_api.db import get_engine
from vocab_api.main import app

DEFAULT_TEST_DATABASE_URL = "postgresql+psycopg://vocab:vocab@127.0.0.1:5432/vocab_test"
ALEMBIC_INI = Path(__file__).parent.parent / "alembic.ini"


@pytest.fixture(scope="session")
def database_url() -> str:
    """Create a fresh test database once per test run and apply all migrations to it."""
    url = os.environ.get("TEST_DATABASE_URL", DEFAULT_TEST_DATABASE_URL)
    _recreate_database(url)

    # The app and Alembic both read DATABASE_URL: point them to the test database.
    os.environ["DATABASE_URL"] = url
    get_engine.cache_clear()

    # Build the schema with the real migrations, so the migrations are tested too.
    command.upgrade(Config(ALEMBIC_INI), "head")
    return url


@pytest.fixture
def client(database_url: str) -> Iterator[TestClient]:
    """HTTP client for the app, with empty tables after each test."""
    with TestClient(app) as test_client:
        yield test_client

    with get_engine().begin() as connection:
        connection.execute(text("TRUNCATE cards, review_log RESTART IDENTITY"))


@dataclass
class FakeClock:
    """Controls what the app sees as "today", so tests can move time forward."""

    today: date

    def advance(self, days: int) -> None:
        self.today += timedelta(days=days)


@pytest.fixture
def clock(client: TestClient) -> Iterator[FakeClock]:
    """Replace the app's real clock with a fake one, starting on a fixed date."""
    fake_clock = FakeClock(today=date(2026, 1, 10))
    app.dependency_overrides[get_today] = lambda: fake_clock.today
    yield fake_clock
    app.dependency_overrides.pop(get_today)


def _recreate_database(url: str) -> None:
    name = make_url(url).database or ""

    # Safety net: this function drops the database, never let it touch a real one.
    if not name.endswith("_test"):
        raise RuntimeError(f"Refusing to recreate {name!r}: test database names must end in _test")

    # Database names are identifiers, which cannot be passed as bound parameters,
    # so the name is checked against a strict pattern before being put in the SQL.
    if not re.fullmatch(r"[a-z0-9_]+", name):
        raise RuntimeError(f"Invalid test database name: {name!r}")

    # DROP/CREATE DATABASE cannot run inside a transaction: connect to the maintenance
    # database "postgres" in autocommit mode.
    admin_engine = create_engine(
        make_url(url).set(database="postgres"), isolation_level="AUTOCOMMIT"
    )
    with admin_engine.connect() as connection:
        connection.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        connection.execute(text(f'CREATE DATABASE "{name}"'))
    admin_engine.dispose()
