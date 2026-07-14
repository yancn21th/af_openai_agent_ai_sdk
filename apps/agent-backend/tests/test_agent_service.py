import asyncio
from types import SimpleNamespace

from agent_backend import agent_service
from openai.types.responses.response_usage import InputTokensDetails


def test_build_conversation_input_preserves_text_history() -> None:
    messages = [
        {
            "role": "user",
            "parts": [
                {"type": "text", "text": "Hello"},
                {"type": "text", "text": "from the browser"},
            ],
        },
        {
            "role": "assistant",
            "parts": [{"type": "text", "text": "Hi there"}],
        },
        {
            "role": "user",
            "parts": [{"type": "image", "text": "ignored"}],
        },
        {
            "role": 123,
            "parts": [{"type": "text", "text": "ignored"}],
        },
    ]

    result = agent_service.build_conversation_input(messages)

    assert result == [
        {"role": "user", "content": "Hello\nfrom the browser"},
        {"role": "assistant", "content": "Hi there"},
    ]


def test_stream_agent_turn_yields_only_text_deltas(monkeypatch) -> None:
    captured: dict[str, object] = {}

    class FakeRunResult:
        async def stream_events(self):
            yield SimpleNamespace(
                type="raw_response_event",
                data=SimpleNamespace(type="response.created"),
            )
            yield SimpleNamespace(
                type="raw_response_event",
                data=SimpleNamespace(
                    type="response.output_text.delta",
                    delta="Real ",
                ),
            )
            yield SimpleNamespace(type="run_item_stream_event", data=None)
            yield SimpleNamespace(
                type="raw_response_event",
                data=SimpleNamespace(
                    type="response.output_text.delta",
                    delta="reply",
                ),
            )

    def fake_run_streamed(agent: object, input_items: object):
        captured["agent"] = agent
        captured["input_items"] = input_items
        return FakeRunResult()

    monkeypatch.setattr(agent_service, "get_chat_agent", lambda: object())
    monkeypatch.setattr(agent_service.Runner, "run_streamed", fake_run_streamed)

    async def collect_chunks() -> list[str]:
        return [
            chunk
            async for chunk in agent_service.stream_agent_turn(
                [
                    {
                        "role": "user",
                        "parts": [{"type": "text", "text": "Hello from the web client"}],
                    }
                ]
            )
        ]

    chunks = asyncio.run(collect_chunks())

    assert chunks == ["Real ", "reply"]
    assert captured["input_items"] == [
        {"role": "user", "content": "Hello from the web client"}
    ]


def test_input_tokens_details_defaults_cache_write_tokens_after_patch() -> None:
    details = InputTokensDetails(cached_tokens=0)

    assert details.cached_tokens == 0
    assert details.cache_write_tokens == 0
