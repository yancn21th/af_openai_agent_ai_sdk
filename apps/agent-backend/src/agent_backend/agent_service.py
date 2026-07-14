from __future__ import annotations

from collections.abc import AsyncIterator, Sequence
from functools import lru_cache
from typing import Any

from agents import Agent, Runner, set_tracing_disabled
from agents.models.openai_chatcompletions import OpenAIChatCompletionsModel
from openai import AsyncAzureOpenAI
from openai.types.responses.response_usage import InputTokensDetails

from .config import AzureOpenAISettings, load_azure_openai_settings


def _patch_input_tokens_details_defaults() -> None:
    original_init = InputTokensDetails.__init__

    if getattr(original_init, "_chat_poc_patched", False):
        return

    def patched_init(self, /, **data):
        data.setdefault("cache_write_tokens", 0)
        original_init(self, **data)

    setattr(patched_init, "_chat_poc_patched", True)
    InputTokensDetails.__init__ = patched_init


_patch_input_tokens_details_defaults()
set_tracing_disabled(True)

_AGENT_INSTRUCTIONS = (
    "You are a helpful assistant for a minimal chat proof of concept. "
    "Answer clearly and concisely."
)


@lru_cache(maxsize=1)
def get_azure_openai_settings() -> AzureOpenAISettings:
    return load_azure_openai_settings()


@lru_cache(maxsize=1)
def get_azure_openai_client() -> AsyncAzureOpenAI:
    settings = get_azure_openai_settings()
    return AsyncAzureOpenAI(
        api_key=settings.api_key,
        api_version=settings.api_version,
        azure_endpoint=settings.endpoint,
        azure_deployment=settings.chat_deployment,
    )


@lru_cache(maxsize=1)
def get_chat_agent() -> Agent[Any]:
    settings = get_azure_openai_settings()
    model = OpenAIChatCompletionsModel(
        model=settings.chat_deployment,
        openai_client=get_azure_openai_client(),
    )

    return Agent(
        name="chat-poc-agent",
        instructions=_AGENT_INSTRUCTIONS,
        model=model,
    )


def _flatten_text_parts(parts: Sequence[dict[str, Any]]) -> str:
    text_segments: list[str] = []

    for part in parts:
        if part.get("type") != "text":
            continue

        text = part.get("text")
        if isinstance(text, str) and text:
            text_segments.append(text)

    return "\n".join(text_segments).strip()


def build_conversation_input(messages: Sequence[dict[str, Any]]) -> list[dict[str, str]]:
    input_items: list[dict[str, str]] = []

    for message in messages:
        role = message.get("role")
        parts = message.get("parts")

        if not isinstance(role, str) or not isinstance(parts, list):
            continue

        content = _flatten_text_parts(parts)
        if not content:
            continue

        input_items.append(
            {
                "role": role,
                "content": content,
            }
        )

    return input_items


async def stream_agent_turn(messages: Sequence[dict[str, Any]]) -> AsyncIterator[str]:
    result = Runner.run_streamed(get_chat_agent(), build_conversation_input(messages))

    async for event in result.stream_events():
        if (
            event.type == "raw_response_event"
            and event.data.type == "response.output_text.delta"
            and event.data.delta
        ):
            yield event.data.delta
