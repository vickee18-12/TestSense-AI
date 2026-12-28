
from app.core.config import get_settings
from app.providers.base import EmbeddingProvider
from app.providers.local_provider import LocalEmbeddingProvider
from app.providers.openai_provider import OpenAIEmbeddingProvider


def get_embedding_provider(
    provider_name: str | None = None,
) -> EmbeddingProvider:
    """
    Return the configured embedding provider.

    An explicitly supplied provider_name overrides the
    EMBEDDING_PROVIDER environment setting.
    """

    settings = get_settings()

    selected_provider = (
        provider_name or settings.embedding_provider
    ).strip().lower()

    if selected_provider == "local":
        return LocalEmbeddingProvider(
            model_name=settings.local_embedding_model,
        )

    if selected_provider == "openai":
        if not settings.openai_api_key:
            raise ValueError(
                "OPENAI_API_KEY is required when "
                "EMBEDDING_PROVIDER=openai."
            )

        return OpenAIEmbeddingProvider(
            model=settings.openai_embedding_model,
            api_key=settings.openai_api_key,
        )

    raise ValueError(
        f"Unsupported embedding provider: {selected_provider}"
    )
