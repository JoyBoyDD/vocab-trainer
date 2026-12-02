"""Shapes of the JSON accepted and returned by the API (validated by Pydantic)."""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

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
