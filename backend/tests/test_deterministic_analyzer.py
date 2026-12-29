import pytest

from app.services.deterministic_analyzer import DeterministicAnalyzer


@pytest.fixture
def analyzer():
    return DeterministicAnalyzer()


@pytest.mark.parametrize(
    "error, expected_category",
    [
        ("TimeoutError: locator.click timed out", "TIMEOUT"),
        ("Element not found using locator", "LOCATOR"),
        ("AssertionError: expected true but received false", "ASSERTION"),
        ("Network request failed with status 500", "NETWORK"),
        ("Application crashed with an unexpected exception", "APPLICATION"),
        ("Invalid test data provided", "TEST_DATA"),
        ("Something unexpected happened", "UNKNOWN"),
    ]
)
def test_analyzer_classifies_failure(
    analyzer,
    error,
    expected_category
):
    result = analyzer.analyze({
        "test_name": "Sample Playwright test",
        "error": error
    })

    assert result["failure_category"] == expected_category
    assert result["analysis_source"] == "deterministic"
    assert result["probable_cause"]
    assert result["evidence"] == error
    assert result["recommended_actions"]
    assert result["confidence"] in ["High", "Medium", "Low"]


def test_analyzer_returns_timeout_recommendations(analyzer):

    result = analyzer.analyze({
        "error": "TimeoutError: locator.click timed out"
    })

    assert "timeout" in result["probable_cause"].lower()
    assert len(result["recommended_actions"]) >= 3


def test_analyzer_handles_multiple_error_fields(analyzer):

    result = analyzer.analyze({
        "error": "AssertionError: expected true",
        "message": "Actual value was false"
    })

    assert "AssertionError" in result["evidence"]
    assert "Actual value was false" in result["evidence"]


def test_analyzer_rejects_empty_failure(analyzer):

    with pytest.raises(ValueError, match="non-empty dictionary"):
        analyzer.analyze({})


def test_analyzer_rejects_failure_without_error_information(analyzer):

    with pytest.raises(ValueError, match="error information"):
        analyzer.analyze({
            "test_name": "Login test",
            "status": "failed"
        })