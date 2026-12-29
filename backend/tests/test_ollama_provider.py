import httpx
import pytest

from app.providers.ollama_provider import OllamaProvider


def test_ollama_provider_generates_response():
    def mock_handler(request):
        assert request.url.path == "/api/chat"

        payload = __import__("json").loads(request.content)

        assert payload["model"] == "llama3.1:8b"
        assert payload["stream"] is False

        return httpx.Response(
            200,
            json={
                "message": {
                    "role": "assistant",
                    "content": "The locator was not found."
                }
            }
        )

    client = httpx.Client(
        transport=httpx.MockTransport(mock_handler),
        base_url="http://localhost:11434"
    )

    provider = OllamaProvider(client=client)

    result = provider.generate(
        prompt="Why did the Playwright locator fail?"
    )

    assert result == "The locator was not found."


def test_ollama_provider_includes_system_prompt():
    def mock_handler(request):
        import json

        payload = json.loads(request.content)

        assert payload["messages"][0] == {
            "role": "system",
            "content": "You are a test automation expert."
        }

        assert payload["messages"][1] == {
            "role": "user",
            "content": "Analyse this failure."
        }

        return httpx.Response(
            200,
            json={
                "message": {
                    "content": "Analysis completed."
                }
            }
        )

    client = httpx.Client(
        transport=httpx.MockTransport(mock_handler),
        base_url="http://localhost:11434"
    )

    provider = OllamaProvider(client=client)

    result = provider.generate(
        prompt="Analyse this failure.",
        system_prompt="You are a test automation expert."
    )

    assert result == "Analysis completed."


def test_ollama_provider_rejects_empty_prompt():
    provider = OllamaProvider()

    with pytest.raises(ValueError):
        provider.generate("")


def test_ollama_provider_rejects_empty_model_response():
    def mock_handler(request):
        return httpx.Response(
            200,
            json={"message": {"content": ""}}
        )

    client = httpx.Client(
        transport=httpx.MockTransport(mock_handler),
        base_url="http://localhost:11434"
    )

    provider = OllamaProvider(client=client)

    with pytest.raises(RuntimeError, match="empty response"):
        provider.generate("Analyse this failure.")  