from types import SimpleNamespace

import pytest

from app.providers.openai_llm_provider import OpenAILLMProvider


class FakeCompletions:

    def __init__(self, response):
        self.response = response
        self.received_arguments = None

    def create(self, **kwargs):
        self.received_arguments = kwargs
        return self.response


class FakeOpenAIClient:

    def __init__(self, response):
        self.completions = FakeCompletions(response)
        self.chat = SimpleNamespace(
            completions=self.completions
        )


def make_response(content):
    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=content)
            )
        ]
    )


def test_openai_provider_generates_response():

    client = FakeOpenAIClient(
        make_response("The locator was not found.")
    )

    provider = OpenAILLMProvider(client=client)

    result = provider.generate(
        prompt="Analyse the Playwright failure."
    )

    assert result == "The locator was not found."

    arguments = client.completions.received_arguments

    assert arguments["model"] == "gpt-4o-mini"
    assert arguments["temperature"] == 0.2
    assert arguments["messages"] == [
        {
            "role": "user",
            "content": "Analyse the Playwright failure."
        }
    ]


def test_openai_provider_includes_system_prompt():

    client = FakeOpenAIClient(
        make_response("Analysis completed.")
    )

    provider = OpenAILLMProvider(client=client)

    result = provider.generate(
        prompt="Analyse this failure.",
        system_prompt="You are a test automation expert."
    )

    assert result == "Analysis completed."

    arguments = client.completions.received_arguments

    assert arguments["messages"][0] == {
        "role": "system",
        "content": "You are a test automation expert."
    }


def test_openai_provider_rejects_empty_prompt():

    client = FakeOpenAIClient(make_response("Response"))

    provider = OpenAILLMProvider(client=client)

    with pytest.raises(ValueError):
        provider.generate("")


def test_openai_provider_rejects_empty_response():

    client = FakeOpenAIClient(make_response(""))

    provider = OpenAILLMProvider(client=client)

    with pytest.raises(RuntimeError, match="empty response"):
        provider.generate("Analyse this failure.")