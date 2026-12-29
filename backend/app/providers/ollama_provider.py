import httpx

from app.providers.llm_base import LLMProvider


class OllamaProvider(LLMProvider):

    def __init__(
        self,
        model: str = "llama3.1:8b",
        base_url: str = "http://localhost:11434",
        timeout: float = 120.0,
        client: httpx.Client | None = None
    ):
        self.model = model
        self.client = client or httpx.Client(
            base_url=base_url,
            timeout=timeout
        )

    def generate(
        self,
        prompt: str,
        system_prompt: str | None = None
    ) -> str:

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt must be a non-empty string.")

        messages = []

        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })

        messages.append({
            "role": "user",
            "content": prompt
        })

        response = self.client.post(
            "/api/chat",
            json={
                "model": self.model,
                "messages": messages,
                "stream": False
            }
        )

        response.raise_for_status()

        result = response.json()

        content = result.get("message", {}).get("content", "")

        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("Ollama returned an empty response.")

        return content.strip()