from app.core.config import get_settings
from app.providers.llm_base import LLMProvider
from app.providers.ollama_provider import OllamaProvider
from app.providers.openai_llm_provider import OpenAILLMProvider


def get_llm_provider(
    provider_name: str | None = None
) -> LLMProvider:

    settings = get_settings()

    selected_provider = (
        provider_name or settings.llm_provider
    ).strip().lower()

    if selected_provider == "local":
        return OllamaProvider(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url
        )

    if selected_provider == "openai":
        if not settings.openai_api_key:
            raise ValueError(
                "OPENAI_API_KEY is required when LLM_PROVIDER=openai."
            )

        return OpenAILLMProvider(
            model=settings.openai_llm_model,
            api_key=settings.openai_api_key
        )

    raise ValueError(
        f"Unsupported LLM provider: {selected_provider}"
    )