"""Dependencies shared by the routers. FastAPI resolves them for each request."""

from datetime import date
from typing import Annotated

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from vocab_api.clock import get_today
from vocab_api.db import get_session
from vocab_api.models import Card

SessionDep = Annotated[Session, Depends(get_session)]
TodayDep = Annotated[date, Depends(get_today)]


def get_card_or_404(session: Session, card_id: int) -> Card:
    card = session.get(Card, card_id)
    if card is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Card not found")
    return card
