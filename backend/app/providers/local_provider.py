
from sentence_transformers import SentenceTransformer

from app.providers.base import EmbeddingProvider


class LocalEmbeddingProvider(EmbeddingProvider):
    """
    Generate embeddings using a locally running
    Sentence Transformers model.
    """

    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        model=None,
    ):
        self.model_name = model_name

        # Model injection makes the provider easier to unit test.
        self.model = model or SentenceTransformer(model_name)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []

        if not all(isinstance(text, str) and text.strip() for text in texts):
            raise ValueError("All documents must be non-empty strings.")

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )

        return embeddings.tolist()

    def embed_query(self, text: str) -> list[float]:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Query must be a non-empty string.")

        embeddings = self.model.encode(
            [text],
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )

        return embeddings[0].tolist()
