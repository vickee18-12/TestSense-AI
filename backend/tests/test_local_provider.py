
import numpy as np
import pytest

from app.providers.local_provider import LocalEmbeddingProvider


class FakeEmbeddingModel:
    """
    Fake model for testing without downloading
    or loading a real embedding model.
    """

    def encode(
        self,
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    ):
        return np.array([
            [0.1, 0.2, 0.3] for _ in texts
        ])


@pytest.fixture
def embedding_provider():
    return LocalEmbeddingProvider(
        model=FakeEmbeddingModel()
    )


def test_embed_documents_returns_vectors(embedding_provider):
    result = embedding_provider.embed_documents([
        "Login timeout",
        "Locator not found",
    ])

    assert len(result) == 2
    assert len(result[0]) == 3
    assert all(isinstance(value, float) for value in result[0])


def test_embed_query_returns_single_vector(embedding_provider):
    result = embedding_provider.embed_query("Login timeout")

    assert len(result) == 3
    assert all(isinstance(value, float) for value in result)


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
