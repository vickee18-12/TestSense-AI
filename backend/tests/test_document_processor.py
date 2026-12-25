
from app.services.document_processor import create_failure_documents


def test_creates_document_for_failed_attempt():
    executions = [
        {
            "test_title": "Login test",
            "test_file": "tests/login.spec.js",
            "project": "chromium",
            "expected_status": "passed",
            "overall_status": "unexpected",
            "attempts": [
                {
                    "status": "failed",
                    "retry": 0,
                    "duration_ms": 30000,
                    "errors": [
                        {"message": "Timeout 30000ms exceeded"}
                    ],
                    "failure_analysis": [
                        {"category": "TIMEOUT"}
                    ],
                }
            ],
        }
    ]

    documents = create_failure_documents(executions)

    assert len(documents) == 1
    assert documents[0]["metadata"]["test_title"] == "Login test"
    assert documents[0]["metadata"]["failure_categories"] == "TIMEOUT"
    assert "Timeout 30000ms exceeded" in documents[0]["text"]


def test_ignores_successful_attempt_without_errors():
    executions = [
        {
            "test_title": "Login test",
            "attempts": [
                {
                    "status": "passed",
                    "retry": 1,
                    "errors": [],
                    "failure_analysis": [],
                }
            ],
        }
    ]

    documents = create_failure_documents(executions)

    assert documents == []


def test_preserves_failed_retry_attempt():
    executions = [
        {
            "test_title": "Search test",
            "attempts": [
                {
                    "status": "failed",
                    "retry": 0,
                    "errors": [
                        {"message": "Element not found"}
                    ],
                    "failure_analysis": [
                        {"category": "LOCATOR"}
                    ],
                },
                {
                    "status": "passed",
                    "retry": 1,
                    "errors": [],
                    "failure_analysis": [],
                },
            ],
        }
    ]

    documents = create_failure_documents(executions)

    assert len(documents) == 1
    assert documents[0]["metadata"]["retry"] == 0
    assert documents[0]["metadata"]["attempt_status"] == "failed"


def test_generates_deterministic_document_id():
    executions = [
        {
            "test_title": "Checkout test",
            "attempts": [
                {
                    "status": "failed",
                    "retry": 0,
                    "errors": [
                        {"message": "Assertion failed"}
                    ],
                    "failure_analysis": [
                        {"category": "ASSERTION"}
                    ],
                }
            ],
        }
    ]

    first_result = create_failure_documents(executions)
    second_result = create_failure_documents(executions)

    assert first_result[0]["id"] == second_result[0]["id"]


def test_handles_missing_error_messages():
    executions = [
        {
            "test_title": "Payment test",
            "attempts": [
                {
                    "status": "failed",
                    "retry": 0,
                    "errors": [],
                    "failure_analysis": [],
                }
            ],
        }
    ]

    documents = create_failure_documents(executions)

    assert len(documents) == 1
    assert documents[0]["metadata"]["failure_categories"] == "UNKNOWN"
    assert "No error message was provided." in documents[0]["text"]
