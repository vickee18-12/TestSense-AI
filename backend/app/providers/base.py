
from abc import ABC, abstractmethod


class EmbeddingProvider(ABC):
    """
    Common interface for all embedding providers.
    """

    @abstractmethod
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """
        Generate embeddings for multiple documents.
        """
        pass

    @abstractmethod
    def embed_query(self, text: str) -> list[float]:
        """
        Generate an embedding for a single search query.
        """
        pass
