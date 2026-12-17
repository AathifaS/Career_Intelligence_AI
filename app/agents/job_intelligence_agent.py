from app.services.llm_service import gemini_service


class JobIntelligenceAgent:
    """
    AI-based Job Intelligence Agent.

    Uses Gemini to understand a job description and identify
    the skills, responsibilities, qualifications, and
    requirements contained in the job description.
    """

    def analyze(self, job_description):

        if not job_description or not job_description.strip():
            return {
                "status": "error",
                "message": "No job description was provided."
            }

        job_schema = {
            "type": "object",
            "properties": {
                "job_title": {
                    "type": "string"
                },
                "role_summary": {
                    "type": "string"
                },
                "required_skills": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "preferred_skills": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "responsibilities": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "qualifications": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "experience_requirements": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "tools_and_technologies": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "important_competencies": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                }
            },
            "required": [
                "job_title",
                "role_summary",
                "required_skills",
                "preferred_skills",
                "responsibilities",
                "qualifications",
                "experience_requirements",
                "tools_and_technologies",
                "important_competencies"
            ]
        }

        prompt = f"""
You are the Job Intelligence Agent in an
Agentic AI-Based Autonomous Career Intelligence
and Decision Support System.

Your task is to understand and analyze the provided
job description using semantic AI reasoning.

IMPORTANT RULES:

1. Analyze only the information contained in the
   provided job description.
2. Do not use a predefined skill list.
3. Do not perform simple keyword extraction only.
4. Understand the context of the job description.
5. Identify explicitly stated and clearly implied
   requirements.
6. Do not invent requirements that are unsupported
   by the job description.
7. Separate required skills from preferred skills
   when the job description provides enough evidence.
8. Identify the main responsibilities of the role.
9. Identify educational and qualification requirements.
10. Identify experience requirements.
11. Identify tools and technologies mentioned in
    the job description.
12. Identify important professional competencies.
13. If information is unavailable, return an empty list.
14. Do not fabricate salary, market statistics,
    employment probabilities, or other external facts.
15. Return the result according to the provided
    JSON schema.

JOB DESCRIPTION
=========================

{job_description}

Analyze this job description and return a structured
understanding of the role.
"""

        try:

            job_analysis = gemini_service.generate_json(
                prompt,
                job_schema
            )

            return {
                "status": "success",
                "job_analysis": job_analysis
            }

        except Exception as e:

            return {
                "status": "error",
                "message": str(e)
            }


job_intelligence_agent = JobIntelligenceAgent()