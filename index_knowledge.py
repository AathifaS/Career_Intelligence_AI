from app.rag.chunker import text_chunker
from app.rag.embedding_service import embedding_service
from app.rag.vector_store import vector_store


DOCUMENT_PATH = "app/rag/documents/career_knowledge.txt"


def main():

    print("\n========================================")
    print("RAG KNOWLEDGE INDEXING")
    print("========================================\n")

    # ----------------------------------------
    # STEP 1: Read knowledge document
    # ----------------------------------------

    print("Step 1: Reading knowledge document...")

    with open(
        DOCUMENT_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        document_text = file.read()

    print(
        "Document loaded successfully."
    )


    # ----------------------------------------
    # STEP 2: Split document into chunks
    # ----------------------------------------

    print("\nStep 2: Creating text chunks...")

    chunks = text_chunker.split_text(
        document_text
    )

    print(
        f"Created {len(chunks)} chunks."
    )


    # ----------------------------------------
    # STEP 3: Create embeddings
    # ----------------------------------------

    print("\nStep 3: Creating Gemini embeddings...")

    embeddings = embedding_service.create_embeddings(
        chunks
    )

    print(
        f"Created {len(embeddings)} embeddings."
    )


    # ----------------------------------------
    # STEP 4: Store chunks and embeddings
    # ----------------------------------------

    print("\nStep 4: Building vector store...")

    vector_store.add_documents(
        chunks,
        embeddings
    )


    # ----------------------------------------
    # STEP 5: Save vector store
    # ----------------------------------------

    print("\nStep 5: Saving vector store...")

    vector_store.storage_path = (
        "data/career_vector_store.json"
    )

    vector_store.save()

    print(
        "Vector store saved successfully."
    )


    # ----------------------------------------
    # COMPLETE
    # ----------------------------------------

    print("\n========================================")
    print("RAG INDEXING COMPLETED")
    print("========================================")

    print(
        f"\nKnowledge chunks indexed: {len(chunks)}"
    )

    print(
        "\nSaved file:"
    )

    print(
        "data/career_vector_store.json"
    )


if __name__ == "__main__":
    main()