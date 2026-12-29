import pytest
from pydantic import ValidationError

from app.models.rca_response import RCAResponse


@pytest.fixture
def valid_response():
    return {
        "failure_category": "TIMEOUT",
        "failure_summary": "Login test failed due to a locator timeout.",
        "probable_cause": "The target element was not available in time.",
        "evidence": [
            "TimeoutError: locator.click timed out"
        ],
        "confidence": "Medium",
        "recommended_actions": [
            "Verify the locator.",
            "Check element visibility."
        ],
        "similar_failures": [],
        "analysis_source": "deterministic"
    }


def test_rca_response_accepts_valid_data(valid_response):

    response = RCAResponse(**valid_response)

    assert response.failure_category == "TIMEOUT"
    assert response.confidence == "Medium"
    assert response.analysis_source == "deterministic"


def test_rca_response_rejects_invalid_failure_category(valid_response):

    valid_response["failure_category"] = "DATABASE"

    with pytest.raises(ValidationError):
        RCAResponse(**valid_response)


def test_rca_response_rejects_invalid_confidence(valid_response):

    valid_response["confidence"] = "Very High"

    with pytest.raises(ValidationError):
        RCAResponse(**valid_response)


def test_rca_response_rejects_invalid_analysis_source(valid_response):

    valid_response["analysis_source"] = "AI"

    with pytest.raises(ValidationError):
        RCAResponse(**valid_response)


def test_rca_response_rejects_empty_failure_summary(valid_response):

    valid_response["failure_summary"] = ""

    with pytest.raises(ValidationError):
        RCAResponse(**valid_response)


def test_rca_response_uses_empty_list_defaults():

    response = RCAResponse(
        failure_category="UNKNOWN",
        failure_summary="Unknown failure",
        probable_cause="Insufficient evidence.",
        confidence="Low",
        analysis_source="deterministic"
    )

    assert response.evidence == []
    assert response.recommended_actions == []
    assert response.similar_failures == []


def test_rca_response_serializes_to_dictionary(valid_response):

    response = RCAResponse(**valid_response)

    result = response.dict()

    assert result["failure_category"] == "TIMEOUT"
    assert result["analysis_source"] == "deterministic"
    assert isinstance(result["recommended_actions"], list)