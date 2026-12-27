"""HTTP API for the engine."""

from fastapi import FastAPI

app = FastAPI(title="Profit Compass Engine")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
