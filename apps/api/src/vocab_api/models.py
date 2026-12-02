from datetime import date, datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from vocab_api.db import Base
from vocab_api.sm2 import DEFAULT_EASE_FACTOR, ReviewState


class Card(Base):
    """A vocabulary card: an English word or expression and its French meaning."""

    __tablename__ = "cards"
    # "Which cards are due?" is the most frequent query: index the column it filters on.
    __table_args__ = (Index("ix_cards_due_date", "due_date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    word: Mapped[str] = mapped_column(String(200))
    meaning: Mapped[str] = mapped_column(Text)
    example: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # SM-2 scheduling state. The server defaults also fill in rows that existed before
    # these columns were added.
    repetitions: Mapped[int] = mapped_column(server_default="0")
    interval_days: Mapped[int] = mapped_column(server_default="0")
    ease_factor: Mapped[float] = mapped_column(server_default=str(DEFAULT_EASE_FACTOR))
    due_date: Mapped[date] = mapped_column(server_default=func.current_date())

    @property
    def review_state(self) -> ReviewState:
        return ReviewState(
            repetitions=self.repetitions,
            interval_days=self.interval_days,
            ease_factor=self.ease_factor,
        )


class ReviewLog(Base):
    """One row per review: the history used for the daily streak (and future stats)."""

    __tablename__ = "review_log"

    id: Mapped[int] = mapped_column(primary_key=True)
    # SET NULL: deleting a card keeps its reviews in the history, so the streak survives.
    card_id: Mapped[int | None] = mapped_column(
        ForeignKey("cards.id", ondelete="SET NULL"), index=True
    )
    grade: Mapped[int]
    # The app's "today" (see clock.py), like due_date, so both always agree.
    reviewed_on: Mapped[date] = mapped_column(index=True)
    reviewed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
