from app.rag.embedding_service import embedding_service
from app.rag.vector_store import VectorStore
from app.services.llm_service import gemini_service


class RAGService:
    """
    Retrieval-Augmented Generation service.

    Retrieves relevant career knowledge and then
    provides that knowledge to Gemini as context
    for generating a grounded response.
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

    def answer(self, query, top_k=3):

        if not query or not query.strip():

            return {
                "status": "error",
                "message": "No query was provided."
            }

        # ----------------------------------------
        # STEP 1: Create query embedding
        # ----------------------------------------

        query_embedding = (
            embedding_service.create_query_embedding(
                query
            )
        )

        if not query_embedding:

            return {
                "status": "error",
                "message": "Could not create query embedding."
            }

        # ----------------------------------------
        # STEP 2: Retrieve relevant knowledge
        # ----------------------------------------

        retrieved_documents = (
            self.vector_store.search(
                query_embedding,
                top_k=top_k
            )
        )

        if not retrieved_documents:

            return {
                "status": "error",
                "message": "No relevant knowledge was retrieved."
            }

        # ----------------------------------------
        # STEP 3: Build context
        # ----------------------------------------

        context_parts = []

        for index, document in enumerate(
            retrieved_documents,
            start=1
        ):

            context_parts.append(
                f"""
KNOWLEDGE SOURCE {index}

Similarity:
{document["similarity"]}

Content:
{document["text"]}
"""
            )

        context = "\n".join(
            context_parts
        )

        # ----------------------------------------
        # STEP 4: Ask Gemini using retrieved context
        # ----------------------------------------

        prompt = f"""
You are the RAG-based Career Intelligence Assistant
in an Agentic AI-Based Autonomous Career Intelligence
and Decision Support System.

Answer the user's question using the retrieved career
knowledge provided below.

IMPORTANT RULES:

1. Use the retrieved knowledge as the primary evidence.
2. Do not invent facts that are not supported by the
   retrieved knowledge.
3. You may explain or organize the retrieved information
   in a clearer way.
4. If the retrieved knowledge does not contain enough
   information to answer the question, clearly say that
   the available knowledge base does not contain enough
   information.
5. Do not fabricate salary figures, employment statistics,
   or employment probabilities.
6. Keep the answer relevant to career development.
7. Explain the reasoning clearly.
8. Do not simply copy the retrieved text.
9. Synthesize the retrieved information into a useful answer.

USER QUESTION
=========================

{query}

RETRIEVED CAREER KNOWLEDGE
=========================

{context}

Now provide a grounded answer to the user's question.
"""

        try:

            answer = gemini_service.generate(
                prompt
            )

            return {
                "status": "success",
                "query": query,
                "answer": answer,
                "sources": retrieved_documents
            }

        except Exception as e:

            return {
                "status": "error",
                "message": str(e)
            }


rag_service = RAGService()