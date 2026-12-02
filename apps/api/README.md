# vocab-api

Backend API for vocab-trainer (Python, FastAPI). Dependencies are managed with [uv](https://docs.astral.sh/uv/).

## Run locally

```sh
docker compose up -d        # from the repository root: starts PostgreSQL
cp .env.example .env        # local settings (never committed)
uv sync
uv run alembic upgrade head # create or update the database tables
uv run uvicorn vocab_api.main:app --reload
```

## Database migrations

```sh
uv run alembic revision --autogenerate -m "describe the change"  # then review the generated file
uv run alembic upgrade head      # apply all pending migrations
uv run alembic downgrade -1      # undo the last migration
```

The API listens on <http://localhost:8000>. Interactive docs: <http://localhost:8000/docs>.

## Checks

Integration tests need the PostgreSQL container running (`docker compose up -d`). They drop and
recreate a separate `vocab_test` database on each run; override it with `TEST_DATABASE_URL`
(the database name must end in `_test`).

```sh
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy src tests
```
