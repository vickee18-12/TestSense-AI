
from app.providers.provider_factory import get_embedding_provider
from app.vectorstore.chroma_store import ChromaVectorStore


class EmbeddingService:
    """
    Coordinates embedding generation and vector storage.
    """

    def __init__(
        self,
        embedding_provider=None,
        vector_store=None,
    ):
        self.embedding_provider = (
            embedding_provider or get_embedding_provider()
        )

        self.vector_store = (
            vector_store or ChromaVectorStore()
        )

    def store_documents(self, documents: list[dict]) -> int:
        """
        Generate embeddings and store documents in ChromaDB.

        Returns:
            Number of documents processed.
        """

        if not documents:
            return 0

        texts = []

        for document in documents:
            if not isinstance(document, dict):
                raise ValueError("Each document must be a dictionary.")

            text = document.get("text")

            if not isinstance(text, str) or not text.strip():
                raise ValueError("Document text must be non-empty.")

            if not isinstance(document.get("id"), str):
                raise ValueError("Document ID must be a string.")

            texts.append(text)

        embeddings = self.embedding_provider.embed_documents(texts)

        if len(embeddings) != len(documents):
            raise ValueError(
                "Embedding count does not match document count."
            )

        documents_with_embeddings = []

        for document, embedding in zip(documents, embeddings):
            documents_with_embeddings.append({
                "id": document["id"],
                "text": document["text"],
                "embedding": embedding,
                "metadata": document.get("metadata", {}),
            })

        self.vector_store.add_documents(documents_with_embeddings)

        return len(documents)

    def search_similar_failures(
        self,
        query: str,
        n_results: int = 5,
    ) -> list[dict]:
        """
        Generate a query embedding and retrieve similar failures.
        """

        query_embedding = self.embedding_provider.embed_query(query)

        return self.vector_store.search(
            query_embedding=query_embedding,
            n_results=n_results,
        )
