from fastapi.testclient import TestClient

from agent_backend.main import app
from agent_backend import main


def test_chat_stream_returns_streamed_agent_text_from_the_real_agent_path() -> None:
    client = TestClient(app)
    called = {"value": False}

    async def fake_stream(_: object):
        called["value"] = True
        for chunk in ["Real ", "Azure ", "reply"]:
            yield chunk

    original_stream = main.stream_agent_turn
    main.stream_agent_turn = fake_stream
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
    main.stream_agent_turn = original_stream

    payload = "".join(chunks)

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert 'event: message_start' in payload
    assert 'event: text_delta' in payload
    assert '"delta": "Real "' in payload
    assert '"delta": "Azure "' in payload
    assert '"delta": "reply"' in payload
    assert 'event: message_end' in payload
    assert called["value"] is True


def test_chat_stream_emits_a_new_message_id_for_each_turn() -> None:
    client = TestClient(app)

    async def fake_stream(_: object):
        yield "Reusable agent output"

    original_stream = main.stream_agent_turn
    main.stream_agent_turn = fake_stream

    def collect_payload() -> str:
        with client.stream(
            "POST",
            "/chat",
            json={
                "messages": [
                    {
                        "id": "user-1",
                        "role": "user",
                        "parts": [{"type": "text", "text": "Repeatable prompt"}],
                    }
                ]
            },
        ) as response:
            assert response.status_code == 200
            return "".join(response.iter_text())

    first_payload = collect_payload()
    second_payload = collect_payload()
    main.stream_agent_turn = original_stream

    assert first_payload != second_payload


def test_chat_stream_emits_a_terminal_error_event_when_the_agent_fails() -> None:
    client = TestClient(app)

    async def fake_stream(_: object):
        yield "Partial "
        raise RuntimeError("Azure OpenAI request timed out.")

    original_stream = main.stream_agent_turn
    main.stream_agent_turn = fake_stream
    with client.stream(
        "POST",
        "/chat",
        json={
            "messages": [
                {
                    "id": "user-1",
                    "role": "user",
                    "parts": [{"type": "text", "text": "Trigger an error"}],
                }
            ]
        },
    ) as response:
        payload = "".join(response.iter_text())
    main.stream_agent_turn = original_stream

    assert response.status_code == 200
    assert 'event: message_start' in payload
    assert '"delta": "Partial "' in payload
    assert 'event: error' in payload
    assert "Azure OpenAI request timed out." in payload
    assert 'event: message_end' not in payload
