import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()


class EmbeddingService:
    """
    Google Gemini-based embedding service.

    Converts text into numerical vectors for
    semantic retrieval in the RAG system.
    """

    def __init__(self):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY was not found. "
                "Please check your .env file."
            )

        self.client = genai.Client(
            api_key=api_key
        )

        self.model = "gemini-embedding-001"

    def create_embedding(self, text):
        """
        Create an embedding for a single text.
        """

        if not text or not text.strip():
            return None

        result = self.client.models.embed_content(
            model=self.model,
            contents=text,
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_DOCUMENT"
            )
        )

        return result.embeddings[0].values

    def create_query_embedding(self, query):
        """
        Create an embedding for a user search query.
        """

        if not query or not query.strip():
            return None

        result = self.client.models.embed_content(
            model=self.model,
            contents=query,
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_QUERY"
            )
        )

        return result.embeddings[0].values

    def create_embeddings(self, texts):
        """
        Create embeddings for multiple text chunks.
        """

        if not texts:
            return []

        result = self.client.models.embed_content(
            model=self.model,
            contents=texts,
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_DOCUMENT"
            )
        )

        return [
            embedding.values
            for embedding in result.embeddings
        ]


embedding_service = EmbeddingService()