import hashlib
import json
from app.services.text_normalizer import normalize_text

FAILURE_STATUSES = {
    "failed",
    "timedOut",
    "interrupted",
}


def create_failure_documents(executions: list) -> list:
    """
    Convert parsed Playwright executions into structured
    documents suitable for future embedding and RAG retrieval.

    One document is created for each failed attempt.

    Args:
        executions: Normalized test executions from report_parser.

    Returns:
        A list of documents containing:
        - id: Deterministic document identifier
        - text: Human-readable failure information
        - metadata: Structured test and failure information
    """

    documents = []

    for execution in executions:
        if not isinstance(execution, dict):
            continue

        attempts = execution.get("attempts", [])

        if not isinstance(attempts, list):
            continue

        for attempt in attempts:
            if not isinstance(attempt, dict):
                continue

            attempt_status = attempt.get("status")
            errors = attempt.get("errors", [])
            failure_analysis = attempt.get("failure_analysis", [])

            if not isinstance(errors, list):
                errors = []

            if not isinstance(failure_analysis, list):
                failure_analysis = []

            # Ignore successful and skipped attempts without errors.
            is_failure = attempt_status in FAILURE_STATUSES or bool(errors)

            if not is_failure:
                continue

            test_title = execution.get("test_title") or "Unknown test"
            test_file = execution.get("test_file") or "Unknown file"
            project = execution.get("project") or "Unknown project"

            expected_status = execution.get("expected_status")
            overall_status = execution.get("overall_status")

            retry = attempt.get("retry", 0)
            duration_ms = attempt.get("duration_ms", 0)

            error_messages = []

            for error in errors:
                if not isinstance(error, dict):
                    continue

                message = error.get("message")

                if isinstance(message, str) and message.strip():
                    error_messages.append(message.strip())

            categories = []

            for analysis in failure_analysis:
                if not isinstance(analysis, dict):
                    continue

                category = analysis.get("category")

                if isinstance(category, str) and category not in categories:
                    categories.append(category)

            if not categories:
                categories = ["UNKNOWN"]

            error_text = (
                "\n".join(error_messages)
                if error_messages
                else "No error message was provided."
            )

            category_text = ", ".join(categories)

            document_text = (
                f"Test: {test_title}\n"
                f"Test File: {test_file}\n"
                f"Browser Project: {project}\n"
                f"Expected Status: {expected_status}\n"
                f"Overall Test Status: {overall_status}\n"
                f"Attempt Status: {attempt_status}\n"
                f"Retry Number: {retry}\n"
                f"Failure Categories: {category_text}\n"
                f"Error Details:\n{error_text}"
            )
            normalized_text = normalize_text(document_text)

            metadata = {
                "test_title": str(test_title),
                "test_file": str(test_file),
                "project": str(project),
                "expected_status": str(expected_status or "unknown"),
                "overall_status": str(overall_status or "unknown"),
                "attempt_status": str(attempt_status or "unknown"),
                "retry": retry if isinstance(retry, int) else 0,
                "duration_ms": (
                    duration_ms if isinstance(duration_ms, (int, float)) else 0
                ),
                "failure_categories": category_text,
            }

            # Generate a stable ID from the document content and metadata.
            document_payload = {
                "text": document_text,
                "metadata": metadata,
            }

            serialized = json.dumps(
                document_payload,
                sort_keys=True,
                ensure_ascii=False,
            )

            document_id = hashlib.sha256(serialized.encode("utf-8")).hexdigest()

            documents.append(
                {
                    "id": document_id,
                    "text": document_text,
                    "normalized_text": normalized_text,
                    "metadata": metadata,
                }
            )

    return documents
