from datetime import date


def get_today() -> date:
    """FastAPI dependency returning today's date. Tests replace it with a fake clock.

    Uses the server's local date: fine for a single user, as long as the server time zone
    matches the user's. Containers default to UTC, so set TZ when deploying (Phase 6).
    """
    return date.today()
