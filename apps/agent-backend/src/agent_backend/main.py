import asyncio
import json
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

app = FastAPI(title="Agent Backend", version="0.1.0")


@app.get("/health")
async def health() -> dict[str, str]:
    """Expose a tiny readiness surface for the BFF."""

    return {
        "status": "ok",
        "service": "agent-backend",
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }


def _extract_latest_user_text(messages: list[dict[str, Any]]) -> str:
    for message in reversed(messages):
        if message.get("role") != "user":
            continue

        text_parts = [
            part.get("text", "")
            for part in message.get("parts", [])
            if part.get("type") == "text"
        ]
        latest_text = "".join(text_parts).strip()
        if latest_text:
            return latest_text

    return "an empty turn"


def _sse(event: str, data: dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


async def _stubbed_turn_stream(messages: list[dict[str, Any]]):
    latest_user_text = _extract_latest_user_text(messages)
    chunks = [
        "Stubbed ",
        "turn reply to: ",
        latest_user_text,
    ]

    yield _sse("message_start", {"messageId": "assistant-stub"})
    for chunk in chunks:
        yield _sse("text_delta", {"delta": chunk})
        await asyncio.sleep(0.02)
    yield _sse("message_end", {"finishReason": "stop"})


@app.post("/chat")
async def chat(payload: dict[str, Any]) -> StreamingResponse:
    """Return a deterministic stub Agent Stream for one Streamed Turn."""

    messages = payload.get("messages", [])

    return StreamingResponse(
        _stubbed_turn_stream(messages),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-store",
            "Connection": "keep-alive",
        },
    )
