
import pytest

import app.providers.provider_factory as factory


def test_factory_selects_local_provider(monkeypatch):
    monkeypatch.setattr(
        factory,
        "LocalEmbeddingProvider",
        lambda model_name: ("local", model_name),
    )

    result = factory.get_embedding_provider("local")

    assert result[0] == "local"
    assert result[1] == "sentence-transformers/all-MiniLM-L6-v2"


def test_factory_selects_openai_provider(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    monkeypatch.setattr(
        factory,
        "OpenAIEmbeddingProvider",
        lambda model, api_key: ("openai", model, api_key),
    )

    result = factory.get_embedding_provider("openai")

    assert result == (
        "openai",
        "text-embedding-3-small",
        "test-key",
    )


def test_factory_rejects_openai_without_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        factory.get_embedding_provider("openai")


def test_factory_rejects_unsupported_provider():
    with pytest.raises(ValueError, match="Unsupported embedding provider"):
        factory.get_embedding_provider("unsupported")
