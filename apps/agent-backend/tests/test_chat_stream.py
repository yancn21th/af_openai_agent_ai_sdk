from fastapi.testclient import TestClient

from agent_backend.main import app


def test_chat_stream_returns_a_deterministic_stubbed_turn() -> None:
    client = TestClient(app)

    with client.stream(
        "POST",
        "/chat",
        json={
            "messages": [
                {
                    "id": "user-1",
                    "role": "user",
                    "parts": [{"type": "text", "text": "Hello from the web client"}],
                }
            ]
        },
    ) as response:
        chunks = list(response.iter_text())

    payload = "".join(chunks)

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert 'event: message_start' in payload
    assert 'event: text_delta' in payload
    assert "Hello from the web client" in payload
    assert 'event: message_end' in payload
