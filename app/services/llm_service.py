import os
import json

from dotenv import load_dotenv
from google import genai


load_dotenv()


class GeminiService:
    """Common Gemini AI service used by the project agents."""

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")

        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY was not found. "
                "Please check your .env file."
            )

        self.client = genai.Client(api_key=self.api_key)
        self.model = "gemini-3.5-flash-lite"

    def generate(self, prompt):
        """Generate normal text from Gemini."""
        interaction = self.client.interactions.create(
            model=self.model,
            input=prompt
        )
        return interaction.output_text

    def generate_json(self, prompt, schema):
        """Generate structured JSON from Gemini."""
        interaction = self.client.interactions.create(
            model=self.model,
            input=prompt,
            response_format={
                "type": "text",
                "mime_type": "application/json",
                "schema": schema
            }
        )
        return json.loads(interaction.output_text)

    def generate_json_with_search(self, prompt, schema):
        """Generate structured JSON grounded in Google Search."""
        interaction = self.client.interactions.create(
            model=self.model,
            input=prompt,
            tools=[{"type": "google_search"}],
            response_format={
                "type": "text",
                "mime_type": "application/json",
                "schema": schema
            }
        )

        result = json.loads(interaction.output_text)
        citations = []

        for step in getattr(interaction, "steps", []) or []:
            if getattr(step, "type", None) != "model_output":
                continue

            for content_block in getattr(step, "content", []) or []:
                if getattr(content_block, "type", None) != "text":
                    continue

                for annotation in getattr(content_block, "annotations", []) or []:
                    if getattr(annotation, "type", None) == "url_citation":
                        url = getattr(annotation, "url", None)
                        title = getattr(annotation, "title", None)

                        if url and not any(
                            item["url"] == url for item in citations
                        ):
                            citations.append({
                                "title": title or url,
                                "url": url
                            })

        return {
            "result": result,
            "citations": citations
        }


gemini_service = GeminiService()
