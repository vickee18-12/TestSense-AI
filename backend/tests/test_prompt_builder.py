import pytest

from app.services.prompt_builder import PromptBuilder


@pytest.fixture
def prompt_builder():
    return PromptBuilder()


def test_build_prompt_includes_current_failure(prompt_builder):

    current_failure = {
        "test_name": "Login should succeed",
        "error": "TimeoutError: locator.click timed out",
        "category": "TIMEOUT"
    }

    prompt = prompt_builder.build_prompt(
        current_failure,
        []
    )

    assert "Login should succeed" in prompt
    assert "TimeoutError: locator.click timed out" in prompt
    assert "TIMEOUT" in prompt


def test_build_prompt_includes_similar_failures(prompt_builder):

    current_failure = {
        "test_name": "Login should succeed",
        "error": "Locator timeout"
    }

    similar_failures = [
        {
            "text": "Login button was not found.",
            "metadata": {
                "category": "LOCATOR"
            },
            "distance": 0.15
        }
    ]

    prompt = prompt_builder.build_prompt(
        current_failure,
        similar_failures
    )

    assert "Login button was not found." in prompt
    assert "LOCATOR" in prompt
    assert "0.15" in prompt


def test_build_prompt_handles_empty_historical_failures(prompt_builder):

    current_failure = {
        "test_name": "Checkout test",
        "error": "Assertion failed"
    }

    prompt = prompt_builder.build_prompt(
        current_failure,
        []
    )

    assert "No similar historical failures were found." in prompt


def test_build_prompt_rejects_invalid_current_failure(prompt_builder):

    with pytest.raises(ValueError):
        prompt_builder.build_prompt([], [])


def test_build_prompt_rejects_invalid_similar_failures(prompt_builder):

    with pytest.raises(ValueError):
        prompt_builder.build_prompt(
            {"test_name": "Login test"},
            {}
        )


def test_system_prompt_contains_analysis_instructions(prompt_builder):

    assert "Probable root cause" in prompt_builder.SYSTEM_PROMPT
    assert "Evidence" in prompt_builder.SYSTEM_PROMPT
    assert "Recommended actions" in prompt_builder.SYSTEM_PROMPT
    assert "hypotheses" in prompt_builder.SYSTEM_PROMPT