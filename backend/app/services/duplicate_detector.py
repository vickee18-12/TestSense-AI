
import hashlib

from app.services.text_normalizer import normalize_text


def generate_content_hash(text: str) -> str:
    """
    Generate a SHA-256 hash from normalized text.
    """

    normalized = normalize_text(text)

    return hashlib.sha256(
        normalized.encode("utf-8")
    ).hexdigest()


def detect_duplicates(documents: list) -> dict:
    """
    Group documents having identical normalized text.

    Returns:
        unique_documents: One representative per unique group.
        duplicate_groups: Groups containing multiple documents.
        total_documents: Number of valid input documents.
        unique_count: Number of unique normalized documents.
        duplicate_count: Number of documents beyond the representatives.
    """

    groups = {}

    valid_documents = [
        document
        for document in documents
        if isinstance(document, dict)
        and isinstance(document.get("text"), str)
        and document.get("text").strip()
    ]

    for document in valid_documents:
        normalized_text = document.get("normalized_text")

        if not isinstance(normalized_text, str):
            normalized_text = normalize_text(document["text"])

        content_hash = hashlib.sha256(
            normalized_text.encode("utf-8")
        ).hexdigest()

        groups.setdefault(content_hash, []).append(document)

    unique_documents = [
        group[0]
        for group in groups.values()
    ]

    duplicate_groups = [
        group
        for group in groups.values()
        if len(group) > 1
    ]

    total_documents = len(valid_documents)
    unique_count = len(unique_documents)

    return {
        "unique_documents": unique_documents,
        "duplicate_groups": duplicate_groups,
        "total_documents": total_documents,
        "unique_count": unique_count,
        "duplicate_count": total_documents - unique_count,
    }
