
from types import SimpleNamespace

import pytest

from app.providers.openai_provider import OpenAIEmbeddingProvider


class FakeEmbeddingsAPI:
    def create(self, model, input):
        # Deliberately return vectors in reverse order.
        return SimpleNamespace(
            data=[
                SimpleNamespace(
                    index=1,
                    embedding=[0.4, 0.5, 0.6],
                ),
                SimpleNamespace(
                    index=0,
                    embedding=[0.1, 0.2, 0.3],
                ),
            ]
        )


class FakeOpenAIClient:
    def __init__(self):
        self.embeddings = FakeEmbeddingsAPI()


@pytest.fixture
def embedding_provider():
    return OpenAIEmbeddingProvider(
        client=FakeOpenAIClient()
    )


def test_embed_documents_returns_vectors(embedding_provider):
    result = embedding_provider.embed_documents([
        "Login timeout",
        "Locator not found",
    ])

    assert len(result) == 2
    assert result[0] == [0.1, 0.2, 0.3]
    assert result[1] == [0.4, 0.5, 0.6]


def test_embed_query_returns_single_vector(embedding_provider):
    result = embedding_provider.embed_query("Login timeout")

    assert result == [0.1, 0.2, 0.3]


def test_embed_documents_with_empty_list(embedding_provider):
    assert embedding_provider.embed_documents([]) == []


def test_embed_documents_rejects_invalid_text(embedding_provider):
    with pytest.raises(ValueError):
        embedding_provider.embed_documents([
            "Login timeout",
            "",
        ])


@pytest.mark.parametrize("invalid_query", ["", "   ", None, 123])
def test_embed_query_rejects_invalid_input(
    embedding_provider,
    invalid_query,
):
    with pytest.raises(ValueError):
        embedding_provider.embed_query(invalid_query)
