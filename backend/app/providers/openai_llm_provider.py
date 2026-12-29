from openai import OpenAI

from app.providers.llm_base import LLMProvider


class OpenAILLMProvider(LLMProvider):

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        api_key: str | None = None,
        client=None
    ):
        self.model = model
        self.client = client or OpenAI(api_key=api_key)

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

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.2
        )

        content = response.choices[0].message.content

        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("OpenAI returned an empty response.")

        return content.strip()