from fastapi import APIRouter
from sqlalchemy import select

from vocab_api.deps import SessionDep, TodayDep
from vocab_api.models import ReviewLog
from vocab_api.schemas import StreakOut
from vocab_api.streak import compute_streak

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/streak")
def get_streak(session: SessionDep, today: TodayDep) -> StreakOut:
    """Consecutive days with at least one review, and whether today is already done."""
    review_days = set(
        session.scalars(
            select(ReviewLog.reviewed_on).distinct().where(ReviewLog.reviewed_on <= today)
        )
    )
    return StreakOut(
        current=compute_streak(review_days, today),
        reviewed_today=today in review_days,
    )
