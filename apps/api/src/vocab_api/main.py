from fastapi import FastAPI

app = FastAPI(title="vocab-trainer API")


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness check used by Docker, load balancers and Kubernetes probes."""
    return {"status": "ok"}
