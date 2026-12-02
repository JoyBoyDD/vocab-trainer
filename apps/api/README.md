# vocab-api

Backend API for vocab-trainer (Python, FastAPI). Dependencies are managed with [uv](https://docs.astral.sh/uv/).

## Run locally

```sh
uv sync
uv run uvicorn vocab_api.main:app --reload
```

The API listens on <http://localhost:8000>. Interactive docs: <http://localhost:8000/docs>.

## Checks

```sh
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy src tests
```
