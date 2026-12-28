from types import SimpleNamespace

import pytest

from app.providers import llm_provider_factory


def test_factory_returns_ollama_provider(monkeypatch):

    settings = SimpleNamespace(
        llm_provider="local",
        ollama_model="llama3.1:8b",
        ollama_base_url="http://localhost:11434",
        openai_api_key=None,
        openai_llm_model="gpt-4o-mini"
    )

    monkeypatch.setattr(
        llm_provider_factory,
        "get_settings",
        lambda: settings
    )

    provider = llm_provider_factory.get_llm_provider()

    assert isinstance(provider, llm_provider_factory.OllamaProvider)
    assert provider.model == "llama3.1:8b"


def test_factory_returns_openai_provider(monkeypatch):

    settings = SimpleNamespace(
        llm_provider="openai",
        ollama_model="llama3.1:8b",
        ollama_base_url="http://localhost:11434",
        openai_api_key="test-api-key",
        openai_llm_model="gpt-4o-mini"
    )

    monkeypatch.setattr(
        llm_provider_factory,
        "get_settings",
        lambda: settings
    )

    provider = llm_provider_factory.get_llm_provider()

    assert isinstance(
        provider,
        llm_provider_factory.OpenAILLMProvider
    )
    assert provider.model == "gpt-4o-mini"


def test_factory_rejects_openai_without_api_key(monkeypatch):

    settings = SimpleNamespace(
        llm_provider="openai",
        ollama_model="llama3.1:8b",
        ollama_base_url="http://localhost:11434",
        openai_api_key=None,
        openai_llm_model="gpt-4o-mini"
    )

    monkeypatch.setattr(
        llm_provider_factory,
        "get_settings",
        lambda: settings
    )

    with pytest.raises(ValueError, match="OPENAI_API_KEY is required"):
        llm_provider_factory.get_llm_provider()


def test_factory_rejects_unsupported_provider(monkeypatch):

    settings = SimpleNamespace(
        llm_provider="unsupported",
        ollama_model="llama3.1:8b",
        ollama_base_url="http://localhost:11434",
        openai_api_key=None,
        openai_llm_model="gpt-4o-mini"
    )

    monkeypatch.setattr(
        llm_provider_factory,
        "get_settings",
        lambda: settings
    )

    with pytest.raises(ValueError, match="Unsupported LLM provider"):
        llm_provider_factory.get_llm_provider()