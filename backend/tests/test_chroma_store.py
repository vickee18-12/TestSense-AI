
import pytest

from app.vectorstore.chroma_store import ChromaVectorStore


@pytest.fixture
def vector_store(tmp_path):
    return ChromaVectorStore(
        persist_directory=str(tmp_path / "chroma"),
        collection_name="test_failures",
    )


def test_add_and_count_documents(vector_store):
    documents = [
        {
            "id": "failure-001",
            "text": "Login timeout",
            "embedding": [0.1, 0.2, 0.3],
            "metadata": {"category": "TIMEOUT"},
        }
    ]

    vector_store.add_documents(documents)

    assert vector_store.count() == 1


def test_search_returns_similar_documents(vector_store):
    vector_store.add_documents([
        {
            "id": "failure-001",
            "text": "Login timeout",
            "embedding": [1.0, 0.0, 0.0],
            "metadata": {"category": "TIMEOUT"},
        },
        {
            "id": "failure-002",
            "text": "Assertion failure",
            "embedding": [0.0, 1.0, 0.0],
            "metadata": {"category": "ASSERTION"},
        },
    ])

    results = vector_store.search(
        query_embedding=[1.0, 0.0, 0.0],
        n_results=1,
    )

    assert len(results) == 1
    assert results[0]["id"] == "failure-001"


def test_empty_documents_do_nothing(vector_store):
    vector_store.add_documents([])

    assert vector_store.count() == 0


def test_rejects_invalid_document(vector_store):
    with pytest.raises(ValueError):
        vector_store.add_documents([
            {
                "id": "",
                "text": "Login timeout",
                "embedding": [0.1, 0.2, 0.3],
                "metadata": {},
            }
        ])


def test_rejects_invalid_query(vector_store):
    with pytest.raises(ValueError):
        vector_store.search([], n_results=1)


def test_rejects_invalid_result_count(vector_store):
    with pytest.raises(ValueError):
        vector_store.search([0.1, 0.2, 0.3], n_results=0)


def test_documents_persist_after_reopening_store(tmp_path):
    persist_directory = str(tmp_path / "persistent_chroma")

    first_store = ChromaVectorStore(
        persist_directory=persist_directory,
        collection_name="persistent_test",
    )

    first_store.add_documents([
        {
            "id": "failure-persist-001",
            "text": "Login timeout",
            "embedding": [1.0, 0.0, 0.0],
            "metadata": {"category": "TIMEOUT"},
        }
    ])

    second_store = ChromaVectorStore(
        persist_directory=persist_directory,
        collection_name="persistent_test",
    )

    assert second_store.count() == 1

    results = second_store.search(
        query_embedding=[1.0, 0.0, 0.0],
        n_results=1,
    )

    assert results[0]["id"] == "failure-persist-001"
