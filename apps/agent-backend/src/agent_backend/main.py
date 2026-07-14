import asyncio
import json
from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Agent Backend", version="0.1.0")


class MessagePart(BaseModel):
    type: str
    text: Optional[str] = None


class ChatMessage(BaseModel):
    id: str
    role: str
    parts: list[MessagePart] = Field(default_factory=list)


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(default_factory=list)


@app.get("/health")
async def health() -> dict[str, str]:
    """Expose a tiny readiness surface for the BFF."""

    return {
        "status": "ok",
        "service": "agent-backend",
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }
def _format_sse_event(event: str, data: dict[str, str]) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


async def _stubbed_turn_stream(_: list[ChatMessage]):
    message_id = f"assistant-stub-{uuid4().hex}"
    chunks = [
        "Stubbed ",
        "turn reply. ",
        "Azure OpenAI lands in ticket 03.",
    ]

    yield _format_sse_event("message_start", {"messageId": message_id})
    for chunk in chunks:
        yield _format_sse_event("text_delta", {"delta": chunk})
        await asyncio.sleep(0.02)
    yield _format_sse_event("message_end", {"finishReason": "stop"})


@app.post("/chat")
async def chat(payload: ChatRequest) -> StreamingResponse:
    """Return a deterministic stub Agent Stream for one Streamed Turn."""
    return StreamingResponse(
        _stubbed_turn_stream(payload.messages),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-store",
            "Connection": "keep-alive",
        },
    )
