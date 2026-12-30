
import chromadb


class ChromaVectorStore:
    """
    Persistent vector storage using ChromaDB.
    """

    def __init__(
        self,
        persist_directory: str = "data/chroma",
        collection_name: str = "testsense_failures",
    ):
        self.client = chromadb.PersistentClient(
            path=persist_directory
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def add_documents(self, documents: list[dict]) -> None:
        """
        Store documents with precomputed embeddings.
        """

        if not documents:
            return

        ids = []
        texts = []
        embeddings = []
        metadatas = []

        for document in documents:
            if not isinstance(document, dict):
                raise ValueError("Each document must be a dictionary.")

            document_id = document.get("id")
            text = document.get("text")
            embedding = document.get("embedding")
            metadata = document.get("metadata", {})

            if not isinstance(document_id, str) or not document_id:
                raise ValueError("Document ID must be a non-empty string.")

            if not isinstance(text, str) or not text.strip():
                raise ValueError("Document text must be non-empty.")

            if not isinstance(embedding, list) or not embedding:
                raise ValueError("Document embedding must be a non-empty list.")

            if not isinstance(metadata, dict):
                raise ValueError("Document metadata must be a dictionary.")

            if not all(
                isinstance(value, (int, float))
                for value in embedding
            ):
                raise ValueError("Embedding values must be numeric.")

            ids.append(document_id)
            texts.append(text)
            embeddings.append(embedding)
            metadatas.append(metadata)

        self.collection.upsert(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def search(
        self,
        query_embedding: list[float],
        n_results: int = 5,
    ) -> list[dict]:
        """
        Retrieve the most similar stored documents.
        """

        if not isinstance(query_embedding, list) or not query_embedding:
            raise ValueError("Query embedding must be a non-empty list.")

        if n_results <= 0:
            raise ValueError("n_results must be greater than zero.")

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            include=["documents", "metadatas", "distances"],
        )

        retrieved = []

        for index, document_id in enumerate(results["ids"][0]):
            retrieved.append({
                "id": document_id,
                "text": results["documents"][0][index],
                "metadata": results["metadatas"][0][index],
                "distance": results["distances"][0][index],
            })

        return retrieved

    def count(self) -> int:
        return self.collection.count()

    def reset_collection(self) -> None:
        """
        Delete and recreate the failure collection.

        This removes all previously indexed failure documents
        while preserving other collections in the database.
        """
        collection_name = self.collection.name

        self.client.delete_collection(name=collection_name)

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
    )

    def close(self) -> None:
        """
        Release the underlying ChromaDB client resources.
        """
        self.client.close()
