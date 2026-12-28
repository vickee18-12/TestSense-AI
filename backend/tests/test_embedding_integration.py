
from app.providers.local_provider import LocalEmbeddingProvider
from app.services.embedding_service import EmbeddingService
from app.vectorstore.chroma_store import ChromaVectorStore


def test_local_embedding_to_chromadb_integration(tmp_path):
    # Arrange: initialize the actual local embedding model.
    provider = LocalEmbeddingProvider()

    # Use a temporary persistent database for this test.
    vector_store = ChromaVectorStore(
        persist_directory=str(tmp_path / "integration_chroma"),
        collection_name="integration_failures",
    )

    service = EmbeddingService(
        embedding_provider=provider,
        vector_store=vector_store,
    )

    documents = [
        {
            "id": "integration-failure-001",
            "text": (
                "Playwright TimeoutError: login button "
                "locator click exceeded the timeout."
            ),
            "metadata": {
                "test_title": "Login test",
                "failure_category": "TIMEOUT",
            },
        },
        {
            "id": "integration-failure-002",
            "text": (
                "Playwright assertion failed: expected "
                "the checkout confirmation to be visible."
            ),
            "metadata": {
                "test_title": "Checkout test",
                "failure_category": "ASSERTION",
            },
        },
    ]

    # Act: generate embeddings and store the documents.
    stored_count = service.store_documents(documents)

    # Search using a semantically related query.
    results = service.search_similar_failures(
        "Login button click timed out in Playwright",
        n_results=2,
    )

    # Assert: validate ingestion and retrieval.
    assert stored_count == 2
    assert vector_store.count() == 2

    assert len(results) == 2
    assert results[0]["id"] == "integration-failure-001"
    assert results[0]["metadata"]["failure_category"] == "TIMEOUT"

    # Verify the actual embedding dimensions.
    query_vector = provider.embed_query(
        "Login button click timed out in Playwright"
    )

    assert len(query_vector) == 384
