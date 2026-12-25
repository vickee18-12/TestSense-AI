
import pytest

from app.services.text_chunker import chunk_text, chunk_documents


def test_short_text_returns_single_chunk():
    result = chunk_text("Short failure message")

    assert result == ["Short failure message"]


def test_long_text_creates_multiple_chunks():
    text = "Failure details " * 150

    result = chunk_text(
        text,
        max_chars=200,
        overlap=30,
    )

    assert len(result) > 1
    assert all(len(chunk) <= 200 for chunk in result)


def test_chunks_preserve_content_with_overlap():
    text = "A " * 100

    result = chunk_text(
        text,
        max_chars=50,
        overlap=10,
    )

    assert len(result) > 1

    # The overlap should retain some context between chunks.
    assert result[0][-10:] in result[1]


def test_empty_text_returns_empty_list():
    assert chunk_text("") == []


def test_invalid_chunk_size_raises_error():
    with pytest.raises(ValueError):
        chunk_text("Some text", max_chars=0)


def test_invalid_overlap_raises_error():
    with pytest.raises(ValueError):
        chunk_text("Some text", max_chars=100, overlap=100)


def test_chunk_documents_preserves_metadata():
    documents = [
        {
            "id": "failure-001",
            "text": "Timeout occurred in login test",
            "normalized_text": "Timeout occurred in login test",
            "metadata": {
                "test_title": "Login test",
                "failure_categories": "TIMEOUT",
            },
        }
    ]

    result = chunk_documents(documents)

    assert len(result) == 1
    assert result[0]["parent_document_id"] == "failure-001"
    assert result[0]["metadata"]["test_title"] == "Login test"
    assert result[0]["metadata"]["chunk_index"] == 0
    assert result[0]["metadata"]["total_chunks"] == 1


def test_chunk_documents_generates_unique_chunk_ids():
    documents = [
        {
            "id": "failure-002",
            "text": "Timeout details " * 100,
            "normalized_text": "Timeout details " * 100,
            "metadata": {},
        }
    ]

    result = chunk_documents(
        documents,
        max_chars=200,
        overlap=30,
    )

    chunk_ids = [chunk["id"] for chunk in result]

    assert len(chunk_ids) > 1
    assert len(chunk_ids) == len(set(chunk_ids))


def test_chunk_documents_retains_original_text():
    original = "Timeout occurred at /orders/12345"

    documents = [
        {
            "id": "failure-003",
            "text": original,
            "normalized_text": "Timeout occurred at {PATH}",
            "metadata": {},
        }
    ]

    result = chunk_documents(documents)

    assert result[0]["original_text"] == original
    assert "{PATH}" in result[0]["text"]
