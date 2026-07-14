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
    assert "Stubbed " in payload
    assert "Azure OpenAI lands in ticket 03." in payload
    assert 'event: message_end' in payload


def test_chat_stream_keeps_the_stub_text_fixed_while_issuing_new_message_ids() -> None:
    client = TestClient(app)

    def collect_payload(user_text: str) -> str:
        with client.stream(
            "POST",
            "/chat",
            json={
                "messages": [
                    {
                        "id": "user-1",
                        "role": "user",
                        "parts": [{"type": "text", "text": user_text}],
                    }
                ]
            },
        ) as response:
            assert response.status_code == 200
            return "".join(response.iter_text())

    first_payload = collect_payload("First turn")
    second_payload = collect_payload("Second turn")

    assert "First turn" not in first_payload
    assert "Second turn" not in second_payload
    assert "Azure OpenAI lands in ticket 03." in first_payload
    assert "Azure OpenAI lands in ticket 03." in second_payload
    assert first_payload != second_payload
