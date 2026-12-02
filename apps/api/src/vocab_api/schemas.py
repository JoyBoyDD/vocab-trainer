"""Shapes of the JSON accepted and returned by the API (validated by Pydantic)."""

from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from vocab_api.sm2 import MAX_GRADE, MIN_GRADE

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
