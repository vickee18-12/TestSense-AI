import json

import pytest
from pydantic import ValidationError

from app.services.llm_response_parser import LLMResponseParser


@pytest.fixture
def valid_llm_response():
    return {
        "failure_category": "TIMEOUT",
        "failure_summary": "Login test failed due to a locator timeout.",
        "probable_cause": "The target element did not become available in time.",
        "evidence": [
            "TimeoutError: locator.click timed out"
        ],
        "confidence": "Medium",
        "recommended_actions": [
            "Verify the locator.",
            "Check element visibility."
        ]
    }


def test_parser_accepts_valid_json(valid_llm_response):

    output = json.dumps(valid_llm_response)

    result = LLMResponseParser.parse(output)

    assert result.failure_category == "TIMEOUT"
    assert result.analysis_source == "llm"
    assert result.confidence == "Medium"


def test_parser_accepts_markdown_json(valid_llm_response):

    output = f"```json\n{json.dumps(valid_llm_response)}\n```"

    result = LLMResponseParser.parse(output)

    assert result.failure_category == "TIMEOUT"
    assert result.analysis_source == "llm"


def test_parser_rejects_invalid_json():

    with pytest.raises(ValueError, match="invalid JSON"):
        LLMResponseParser.parse("{invalid json}")


def test_parser_rejects_empty_output():

    with pytest.raises(ValueError, match="non-empty string"):
        LLMResponseParser.parse("")


def test_parser_rejects_json_array():

    with pytest.raises(ValueError, match="JSON object"):
        LLMResponseParser.parse('["TIMEOUT", "ASSERTION"]')


def test_parser_rejects_invalid_category(valid_llm_response):

    valid_llm_response["failure_category"] = "DATABASE"

    with pytest.raises(ValueError, match="failed RCA validation"):
        LLMResponseParser.parse(json.dumps(valid_llm_response))


def test_parser_rejects_missing_required_fields():

    output = json.dumps({
        "failure_category": "TIMEOUT",
        "failure_summary": "Login failed."
    })

    with pytest.raises(ValueError, match="failed RCA validation"):
        LLMResponseParser.parse(output)


def test_parser_overrides_analysis_source(valid_llm_response):

    valid_llm_response["analysis_source"] = "deterministic"

    result = LLMResponseParser.parse(
        json.dumps(valid_llm_response)
    )

    assert result.analysis_source == "llm"


def test_parser_includes_retrieved_similar_failures(valid_llm_response):

    similar_failures = [
        {
            "id": "failure-001",
            "text": "Previous login timeout",
            "distance": 0.12
        }
    ]

    result = LLMResponseParser.parse(
        json.dumps(valid_llm_response),
        similar_failures=similar_failures
    )

    assert result.similar_failures == similar_failures


def test_parser_handles_json_fence_without_language(valid_llm_response):

    output = f"```\n{json.dumps(valid_llm_response)}\n```"

    result = LLMResponseParser.parse(output)

    assert result.failure_category == "TIMEOUT"