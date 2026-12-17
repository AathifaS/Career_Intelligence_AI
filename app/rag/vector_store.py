import json
import os

import numpy as np


class VectorStore:
    """
    Simple local vector store.

    Stores text chunks together with their embeddings
    and performs semantic similarity search.
    """

    def __init__(self, storage_path="app/rag/vector_store.json"):
        self.storage_path = storage_path
        self.documents = []

    def add_documents(self, chunks, embeddings):
        """
        Add text chunks and their embeddings to the store.
        """

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks and embeddings must be equal."
            )

        self.documents = []

        for chunk, embedding in zip(chunks, embeddings):

            self.documents.append(
                {
                    "text": chunk,
                    "embedding": embedding
                }
            )

    def save(self):
        """
        Save the vector store to a JSON file.
        """

        folder = os.path.dirname(self.storage_path)

        if folder:
            os.makedirs(
                folder,
                exist_ok=True
            )

        with open(
            self.storage_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                self.documents,
                file
            )

    def load(self):
        """
        Load the vector store from a JSON file.
        """

        if not os.path.exists(self.storage_path):
            return False

        with open(
            self.storage_path,
            "r",
            encoding="utf-8"
        ) as file:

            self.documents = json.load(file)

        return True

    def search(self, query_embedding, top_k=3):
        """
        Find the most semantically similar documents.
        """

        if not self.documents:
            return []

        query_vector = np.array(
            query_embedding,
            dtype=float
        )

        results = []

        for document in self.documents:

            document_vector = np.array(
                document["embedding"],
                dtype=float
            )

            similarity = np.dot(
                query_vector,
                document_vector
            )

            results.append(
                {
                    "text": document["text"],
                    "similarity": float(similarity)
                }
            )

        results.sort(
            key=lambda item: item["similarity"],
            reverse=True
        )

        return results[:top_k]


vector_store = VectorStore()