from app.vectorstore.chroma_store import ChromaVectorStore


def test_close_releases_chroma_client(tmp_path):
    store = ChromaVectorStore(
        persist_directory=str(tmp_path / "chroma"),
        collection_name="lifecycle_test",
    )

    assert store.client._closed is False

    store.close()

    assert store.client._closed is True