from app.services.llm_service import gemini_service


class ProfileAnalysisAgent:
    """
    AI-based Profile Analysis Agent.

    Uses Gemini to understand the candidate's resume
    and return structured profile information.
    """

    def analyze(self, resume_text):

        if not resume_text or not resume_text.strip():
            return {
                "status": "error",
                "message": "No resume text was provided."
            }

        profile_schema = {
            "type": "object",
            "properties": {
                "candidate_name": {
                    "type": "string"
                },
                "education": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "technical_skills": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "soft_skills": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "projects": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "experience": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "certifications": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "strengths": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "improvement_areas": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "career_interests": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                }
            },
            "required": [
                "candidate_name",
                "education",
                "technical_skills",
                "soft_skills",
                "projects",
                "experience",
                "certifications",
                "strengths",
                "improvement_areas",
                "career_interests"
            ]
        }

        prompt = f"""
You are the Profile Analysis Agent in an
Agentic AI-Based Autonomous Career Intelligence
and Decision Support System.

Analyze the candidate's resume carefully.

IMPORTANT RULES:

1. Use only information supported by the resume.
2. Do not invent information.
3. Do not use a predefined skill list.
4. Do not perform simple keyword matching.
5. Understand skills from the context of the resume.
6. If information is not available, return an empty list.
7. Return information matching the provided JSON schema.

Analyze:

- Candidate name
- Education
- Technical skills
- Soft skills
- Projects
- Experience
- Certifications
- Strengths
- Improvement areas
- Career interests

For career interests, use only evidence from the resume.
Do not make unsupported assumptions.

RESUME:
-------------------------
{resume_text}
-------------------------
"""

        try:

            profile = gemini_service.generate_json(
                prompt,
                profile_schema
            )

            return {
                "status": "success",
                "profile": profile
            }

        except Exception as e:

            return {
                "status": "error",
                "message": str(e)
            }


profile_analysis_agent = ProfileAnalysisAgent()