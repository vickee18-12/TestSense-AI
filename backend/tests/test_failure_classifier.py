
import pytest

from app.services.failure_classifier import classify_failure


@pytest.mark.parametrize(
    "message, expected_category",
    [
        (
            "TimeoutError: locator.click: Timeout 30000ms exceeded.",
            "TIMEOUT",
        ),
        (
            "Strict mode violation: locator resolved to multiple elements.",
            "LOCATOR",
        ),
        (
            "AssertionError: Expected value to equal 100.",
            "ASSERTION",
        ),
        (
            "net::ERR_CONNECTION_REFUSED",
            "NETWORK",
        ),
        (
            "HTTP 500 Internal Server Error",
            "APPLICATION",
        ),
        (
            "Invalid test data provided",
            "TEST_DATA",
        ),
        (
            "Unexpected browser behaviour",
            "UNKNOWN",
        ),
    ],
)
def test_classify_failure(message, expected_category):
    result = classify_failure(message)

    assert result["category"] == expected_category


def test_classify_failure_returns_reason():
    result = classify_failure("Timeout 30000ms exceeded")

    assert result["reason"]
    assert result["matched_rule"] is not None


def test_classify_failure_with_empty_message():
    result = classify_failure("")

    assert result["category"] == "UNKNOWN"
    assert result["confidence"] == 0.0


def test_classify_failure_with_none():
    result = classify_failure(None)

    assert result["category"] == "UNKNOWN"
    assert result["matched_rule"] is None
