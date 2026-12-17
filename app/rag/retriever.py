from app.rag.embedding_service import embedding_service
from app.rag.vector_store import VectorStore


class CareerKnowledgeRetriever:
    """
    Retrieves relevant career knowledge from the
    local vector store using semantic similarity.
    """

    def __init__(self):

        self.vector_store = VectorStore(
            storage_path="data/career_vector_store.json"
        )

        loaded = self.vector_store.load()

        if not loaded:
            raise FileNotFoundError(
                "Career vector store was not found. "
                "Please run index_knowledge.py first."
            )

    def retrieve(self, query, top_k=3):

        if not query or not query.strip():
            return []

        query_embedding = (
            embedding_service.create_query_embedding(
                query
            )
        )

        if not query_embedding:
            return []

        results = self.vector_store.search(
            query_embedding,
            top_k=top_k
        )

        return results


career_knowledge_retriever = CareerKnowledgeRetriever()