import pytest

from app.services.deterministic_analyzer import DeterministicAnalyzer
from app.services.rca_formatter import RCAFormatter


@pytest.fixture
def failure():
    return {
        "test_name": "Login should succeed",
        "error": "TimeoutError: locator.click timed out"
    }


def test_formatter_converts_deterministic_analysis(failure):

    analyzer = DeterministicAnalyzer()

    analysis = analyzer.analyze(failure)

    response = RCAFormatter.format_deterministic(
        failure=failure,
        analysis=analysis
    )

    assert response.failure_category == "TIMEOUT"
    assert response.analysis_source == "deterministic"
    assert response.confidence == "Medium"
    assert response.evidence == [
        "TimeoutError: locator.click timed out"
    ]
    assert response.recommended_actions


def test_formatter_includes_similar_failures(failure):

    analyzer = DeterministicAnalyzer()
    analysis = analyzer.analyze(failure)

    similar_failures = [
        {
            "id": "failure-001",
            "text": "Previous login timeout",
            "distance": 0.12
        }
    ]

    response = RCAFormatter.format_deterministic(
        failure=failure,
        analysis=analysis,
        similar_failures=similar_failures
    )

    assert response.similar_failures == similar_failures


def test_formatter_rejects_invalid_failure():

    with pytest.raises(ValueError, match="Failure must be a dictionary"):
        RCAFormatter.format_deterministic(
            failure="invalid",
            analysis={}
        )


def test_formatter_rejects_invalid_analysis(failure):

    with pytest.raises(ValueError, match="Analysis must be a dictionary"):
        RCAFormatter.format_deterministic(
            failure=failure,
            analysis="invalid"
        )