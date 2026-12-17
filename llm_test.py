from app.services.llm_service import gemini_service


prompt = """
You are an AI career assistant.

Explain in two simple sentences why analyzing a student's resume
is useful for career planning.
"""

response = gemini_service.generate(prompt)

print("Gemini response:")
print(response)