from app.rag.embedding_service import embedding_service


text = """
Machine learning engineers develop and deploy
machine learning models and applications.
"""


print("\nCreating embedding...\n")

embedding = embedding_service.create_embedding(text)

print("Embedding created successfully.")
print("Embedding type:", type(embedding))
print("Embedding dimensions:", len(embedding))
print("First 5 values:", embedding[:5])