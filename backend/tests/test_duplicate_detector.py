
from app.services.duplicate_detector import (
    generate_content_hash,
    detect_duplicates,
)


def test_identical_text_generates_same_hash():
    text = "TimeoutError: locator.click failed"

    first_hash = generate_content_hash(text)
    second_hash = generate_content_hash(text)

    assert first_hash == second_hash


def test_different_text_generates_different_hash():
    first_hash = generate_content_hash("Timeout occurred")
    second_hash = generate_content_hash("Assertion failed")

    assert first_hash != second_hash


def test_normalized_text_generates_same_hash():
    first = "Order URL: https://example.com/orders/12345"
    second = "Order URL: https://example.com/orders/67890"

    assert generate_content_hash(first) == generate_content_hash(second)


def test_detects_duplicate_documents():
    documents = [
        {
            "id": "failure-001",
            "text": "TimeoutError: locator.click failed",
        },
        {
            "id": "failure-002",
            "text": "TimeoutError: locator.click failed",
        },
    ]

    result = detect_duplicates(documents)

    assert result["total_documents"] == 2
    assert result["unique_count"] == 1
    assert result["duplicate_count"] == 1
    assert len(result["duplicate_groups"]) == 1


def test_keeps_unique_documents():
    documents = [
        {"id": "failure-001", "text": "Timeout occurred"},
        {"id": "failure-002", "text": "Assertion failed"},
    ]

    result = detect_duplicates(documents)

    assert result["unique_count"] == 2
    assert result["duplicate_count"] == 0
    assert result["duplicate_groups"] == []


def test_empty_document_list():
    result = detect_duplicates([])

    assert result["total_documents"] == 0
    assert result["unique_count"] == 0
    assert result["duplicate_count"] == 0


def test_ignores_invalid_documents():
    documents = [
        {"id": "failure-001", "text": "Timeout occurred"},
        None,
        {"id": "failure-002", "text": ""},
        {"id": "failure-003", "text": 123},
    ]

    result = detect_duplicates(documents)

    assert result["total_documents"] == 1
    assert result["unique_count"] == 1
