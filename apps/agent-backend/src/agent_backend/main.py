from datetime import datetime, timezone

from fastapi import FastAPI

app = FastAPI(title="Agent Backend", version="0.1.0")


@app.get("/health")
async def health() -> dict[str, str]:
    """Expose a tiny readiness surface for the BFF."""

    return {
        "status": "ok",
        "service": "agent-backend",
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }
