from datetime import timedelta

from fastapi import APIRouter
from sqlalchemy import select

from vocab_api import sm2
from vocab_api.deps import SessionDep, TodayDep, get_card_or_404
from vocab_api.models import Card, ReviewLog
from vocab_api.schemas import CardOut, ReviewIn

router = APIRouter(tags=["reviews"])


@router.get("/reviews/due")
def list_due_cards(session: SessionDep, today: TodayDep) -> list[CardOut]:
    """Cards to review today: due today or overdue, the most overdue first."""
    cards = session.scalars(
        select(Card).where(Card.due_date <= today).order_by(Card.due_date, Card.id)
    )
    return [CardOut.model_validate(card) for card in cards]


@router.post("/cards/{card_id}/review")
def review_card(card_id: int, payload: ReviewIn, session: SessionDep, today: TodayDep) -> CardOut:
    """Record a review graded from 0 (blackout) to 5 (perfect) and schedule the next one."""
    card = get_card_or_404(session, card_id)

    new_state = sm2.review(card.review_state, payload.grade)

    card.repetitions = new_state.repetitions
    card.interval_days = new_state.interval_days
    card.ease_factor = new_state.ease_factor
    card.due_date = today + timedelta(days=new_state.interval_days)
    session.add(ReviewLog(card_id=card.id, grade=payload.grade, reviewed_on=today))
    session.commit()  # card update and history row: both saved, or neither
    session.refresh(card)
    return CardOut.model_validate(card)
