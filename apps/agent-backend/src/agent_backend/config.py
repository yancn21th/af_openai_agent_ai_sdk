from __future__ import annotations

import os
from collections.abc import Mapping

from pydantic import BaseModel, ConfigDict, model_validator


class AzureOpenAISettings(BaseModel):
    model_config = ConfigDict(extra="ignore")

    azure_openai_api_key: str | None = None
    azure_openai_endpoint: str | None = None
    azure_openai_api_version: str | None = None
    azure_openai_chat_deployment: str | None = None

    llm_api_key: str | None = None
    llm_api_base: str | None = None
    llm_api_version: str | None = None
    llm_model: str | None = None

    @model_validator(mode="after")
    def validate_resolved_settings(self) -> "AzureOpenAISettings":
        missing_fields: list[str] = []

        if not self.api_key:
            missing_fields.append("AZURE_OPENAI_API_KEY or LLM_API_KEY")
        if not self.endpoint:
            missing_fields.append("AZURE_OPENAI_ENDPOINT or LLM_API_BASE")
        if not self.api_version:
            missing_fields.append("AZURE_OPENAI_API_VERSION or LLM_API_VERSION")
        if not self.chat_deployment:
            missing_fields.append("AZURE_OPENAI_CHAT_DEPLOYMENT or LLM_MODEL")

        if missing_fields:
            raise ValueError(
                "Missing Azure OpenAI configuration: " + ", ".join(missing_fields)
            )

        return self

    @property
    def api_key(self) -> str:
        return self.azure_openai_api_key or self.llm_api_key or ""

    @property
    def endpoint(self) -> str:
        return self.azure_openai_endpoint or self.llm_api_base or ""

    @property
    def api_version(self) -> str:
        return self.azure_openai_api_version or self.llm_api_version or ""

    @property
    def chat_deployment(self) -> str:
        return self.azure_openai_chat_deployment or self.llm_model or ""


def load_azure_openai_settings(
    env: Mapping[str, str] | None = None,
) -> AzureOpenAISettings:
    source = env if env is not None else os.environ
    return AzureOpenAISettings.model_validate(
        {
            "azure_openai_api_key": source.get("AZURE_OPENAI_API_KEY"),
            "azure_openai_endpoint": source.get("AZURE_OPENAI_ENDPOINT"),
            "azure_openai_api_version": source.get("AZURE_OPENAI_API_VERSION"),
            "azure_openai_chat_deployment": source.get(
                "AZURE_OPENAI_CHAT_DEPLOYMENT"
            ),
            "llm_api_key": source.get("LLM_API_KEY"),
            "llm_api_base": source.get("LLM_API_BASE"),
            "llm_api_version": source.get("LLM_API_VERSION"),
            "llm_model": source.get("LLM_MODEL"),
        }
    )
