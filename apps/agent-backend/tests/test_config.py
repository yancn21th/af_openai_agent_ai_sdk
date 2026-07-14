from agent_backend.config import AzureOpenAISettings


def test_settings_accept_explicit_azure_environment_variables() -> None:
    settings = AzureOpenAISettings.model_validate(
        {
            "azure_openai_api_key": "key",
            "azure_openai_endpoint": "https://example-resource.openai.azure.com/",
            "azure_openai_api_version": "2024-10-21",
            "azure_openai_chat_deployment": "gpt-4.1-mini-deployment",
        }
    )

    assert settings.azure_openai_api_key == "key"
    assert settings.azure_openai_endpoint == "https://example-resource.openai.azure.com/"
    assert settings.azure_openai_api_version == "2024-10-21"
    assert settings.azure_openai_chat_deployment == "gpt-4.1-mini-deployment"


def test_settings_can_fall_back_to_existing_llm_environment_variable_names() -> None:
    settings = AzureOpenAISettings.model_validate(
        {
            "llm_api_key": "legacy-key",
            "llm_api_base": "https://legacy-resource.openai.azure.com/",
            "llm_api_version": "2024-08-01-preview",
            "llm_model": "legacy-deployment",
        }
    )

    assert settings.api_key == "legacy-key"
    assert settings.endpoint == "https://legacy-resource.openai.azure.com/"
    assert settings.api_version == "2024-08-01-preview"
    assert settings.chat_deployment == "legacy-deployment"
