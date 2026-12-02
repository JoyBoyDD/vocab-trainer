from fastapi import FastAPI

from vocab_api.routers import cards, reviews

app = FastAPI(title="vocab-trainer API")
app.include_router(cards.router)
app.include_router(reviews.router)


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness check used by Docker, load balancers and Kubernetes probes."""
    return {"status": "ok"}
