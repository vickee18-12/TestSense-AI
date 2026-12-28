
import pytest

from app.services.embedding_service import EmbeddingService


class FakeEmbeddingProvider:

    def embed_documents(self, texts):
        return [[0.1, 0.2, 0.3] for _ in texts]

    def embed_query(self, text):
        return [0.1, 0.2, 0.3]


class FakeVectorStore:

    def __init__(self):
        self.documents = []
        self.search_results = []

    def add_documents(self, documents):
        self.documents.extend(documents)

    def search(self, query_embedding, n_results=5):
        return self.search_results


@pytest.fixture
def embedding_service():
    provider = FakeEmbeddingProvider()
    store = FakeVectorStore()

    service = EmbeddingService(
        embedding_provider=provider,
        vector_store=store,
    )

    return service, store


def test_store_documents(embedding_service):
    service, store = embedding_service

    documents = [
        {
            "id": "failure-001",
            "text": "Login timeout",
            "metadata": {"category": "TIMEOUT"},
        }
    ]

    result = service.store_documents(documents)

    assert result == 1
    assert len(store.documents) == 1
    assert store.documents[0]["embedding"] == [0.1, 0.2, 0.3]


def test_store_empty_documents(embedding_service):
    service, store = embedding_service

    assert service.store_documents([]) == 0
    assert store.documents == []


def test_store_rejects_invalid_document(embedding_service):
    service, _ = embedding_service

    with pytest.raises(ValueError):
        service.store_documents([
            {"id": "failure-001", "text": ""}
        ])


def test_search_similar_failures(embedding_service):
    service, store = embedding_service

    store.search_results = [
        {
            "id": "failure-001",
            "text": "Login timeout",
            "metadata": {"category": "TIMEOUT"},
            "distance": 0.1,
        }
    ]

    result = service.search_similar_failures(
        "Login button timeout",
        n_results=3,
    )

    assert len(result) == 1
    assert result[0]["id"] == "failure-001"
