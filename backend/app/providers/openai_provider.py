
from openai import OpenAI

from app.providers.base import EmbeddingProvider


class OpenAIEmbeddingProvider(EmbeddingProvider):
    """
    Generate embeddings using the OpenAI Embeddings API.
    """

    def __init__(
        self,
        model: str = "text-embedding-3-small",
        api_key: str | None = None,
        client=None,
    ):
        self.model = model

        # Client injection allows API behavior to be tested
        # without making actual API requests.
        self.client = client or OpenAI(api_key=api_key)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []

        if not all(isinstance(text, str) and text.strip() for text in texts):
            raise ValueError("All documents must be non-empty strings.")

        response = self.client.embeddings.create(
            model=self.model,
            input=texts,
        )

        # Preserve the original input order using API indices.
        ordered_data = sorted(response.data, key=lambda item: item.index)

        return [item.embedding for item in ordered_data]

    def embed_query(self, text: str) -> list[float]:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Query must be a non-empty string.")

        return self.embed_documents([text])[0]
