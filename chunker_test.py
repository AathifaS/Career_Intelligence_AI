from app.rag.chunker import text_chunker


file_path = "app/rag/documents/career_knowledge.txt"


with open(
    file_path,
    "r",
    encoding="utf-8"
) as file:

    document_text = file.read()


print("\nReading career knowledge document...\n")

chunks = text_chunker.split_text(
    document_text
)


print("Document length:", len(document_text))
print("Number of chunks:", len(chunks))


for index, chunk in enumerate(
    chunks,
    start=1
):

    print("\n========================================")
    print(f"CHUNK {index}")
    print("========================================")

    print(chunk)