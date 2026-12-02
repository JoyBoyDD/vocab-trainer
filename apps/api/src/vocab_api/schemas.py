"""Shapes of the JSON accepted and returned by the API (validated by Pydantic)."""

from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from vocab_api.sm2 import MAX_GRADE, MIN_EASE_FACTOR, MIN_GRADE

Word = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
NonEmptyText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class CardIn(BaseModel):
    """Body of POST /cards and PUT /cards/{id}."""

    word: Word
    meaning: NonEmptyText
    example: NonEmptyText | None = None


class CardOut(BaseModel):
    """A card as returned by the API."""

    # Allows building a CardOut directly from a SQLAlchemy Card object
    model_config = ConfigDict(from_attributes=True)

    id: int
    word: str
    meaning: str
    example: str | None
    created_at: datetime

    # Review schedule (read-only: changed only by POST /cards/{id}/review)
    due_date: date
    repetitions: int
    interval_days: int
    ease_factor: float


class ReviewIn(BaseModel):
    """Body of POST /cards/{id}/review."""

    grade: Annotated[int, Field(ge=MIN_GRADE, le=MAX_GRADE)]
    """0 = complete blackout ... 5 = perfect answer."""


class StreakOut(BaseModel):
    """Response of GET /stats/streak."""

    current: int
    """Consecutive days with at least one review (still counts yesterday's streak today)."""

    reviewed_today: bool


class ImportResult(BaseModel):
    """Response of POST /import/tsv."""

    imported: int
    skipped_duplicates: int


class BackupCard(CardIn):
    """A card in a backup file: content and review schedule, without the database id."""

    model_config = ConfigDict(from_attributes=True)

    created_at: datetime
    due_date: date
    repetitions: Annotated[int, Field(ge=0)]
    interval_days: Annotated[int, Field(ge=0)]
    ease_factor: Annotated[float, Field(ge=MIN_EASE_FACTOR)]


class Backup(BaseModel):
    """Body of GET /backup/export and POST /backup/restore.

    The version lets a future app read old backups if the format changes.
    """

    version: Literal[1]
    exported_at: datetime
    cards: list[BackupCard]


class RestoreResult(BaseModel):
    """Response of POST /backup/restore."""

    restored: int
