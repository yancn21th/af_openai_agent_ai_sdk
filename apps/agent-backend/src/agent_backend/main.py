import json
from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from agent_backend.agent_service import stream_agent_turn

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


async def _agent_turn_stream(messages: list[ChatMessage]):
    message_id = f"assistant-{uuid4().hex}"
    yield _format_sse_event("message_start", {"messageId": message_id})

    try:
        async for chunk in stream_agent_turn([message.model_dump() for message in messages]):
            yield _format_sse_event("text_delta", {"delta": chunk})
    except Exception as exc:
        yield _format_sse_event(
            "error",
            {"message": f"Agent Backend failed to complete the Streamed Turn. {exc}"},
        )
        return

    yield _format_sse_event("message_end", {"finishReason": "stop"})


@app.post("/chat")
async def chat(payload: ChatRequest) -> StreamingResponse:
    """Return a single Streamed Turn backed by the Azure OpenAI Agent."""
    return StreamingResponse(
        _agent_turn_stream(payload.messages),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-store",
            "Connection": "keep-alive",
        },
    )
