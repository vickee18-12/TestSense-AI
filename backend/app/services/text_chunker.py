
import hashlib

from app.services.text_normalizer import normalize_text


def chunk_text(
    text: str,
    max_chars: int = 1000,
    overlap: int = 100,
) -> list:
    """
    Split text into manageable chunks with overlapping context.

    Args:
        text: Input text.
        max_chars: Maximum characters per chunk.
        overlap: Number of characters shared between chunks.

    Returns:
        A list of text chunks.
    """

    if not isinstance(text, str) or not text.strip():
        return []

    if max_chars <= 0:
        raise ValueError("max_chars must be greater than zero.")

    if overlap < 0 or overlap >= max_chars:
        raise ValueError(
            "overlap must be non-negative and smaller than max_chars."
        )

    text = text.strip()

    if len(text) <= max_chars:
        return [text]

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + max_chars, len(text))

        # Prefer splitting at a whitespace boundary.
        if end < len(text):
            boundary = text.rfind(" ", start, end)

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        # Move forward while retaining overlapping context.
        next_start = max(start + 1, end - overlap)

        start = next_start

    return chunks


def chunk_documents(
    documents: list,
    max_chars: int = 1000,
    overlap: int = 100,
) -> list:
    """
    Convert failure documents into smaller retrieval chunks.

    Each chunk retains its parent document ID and metadata.
    """

    chunked_documents = []

    for document in documents:
        if not isinstance(document, dict):
            continue

        original_text = document.get("text", "")

        normalized_text = document.get("normalized_text")

        if not isinstance(normalized_text, str):
            normalized_text = normalize_text(original_text)

        parent_id = document.get("id")

        if not isinstance(parent_id, str) or not parent_id:
            continue

        metadata = document.get("metadata", {})

        if not isinstance(metadata, dict):
            metadata = {}

        chunks = chunk_text(
            normalized_text,
            max_chars=max_chars,
            overlap=overlap,
        )

        total_chunks = len(chunks)

        for index, chunk in enumerate(chunks):
            chunk_id = hashlib.sha256(
                f"{parent_id}:{index}:{chunk}".encode("utf-8")
            ).hexdigest()

            chunked_documents.append({
                "id": chunk_id,
                "parent_document_id": parent_id,
                "text": chunk,
                "original_text": original_text,
                "metadata": {
                    **metadata,
                    "parent_document_id": parent_id,
                    "chunk_index": index,
                    "total_chunks": total_chunks,
                },
            })

    return chunked_documents
