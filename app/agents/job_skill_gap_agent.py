from app.services.llm_service import gemini_service


class JobSkillGapAgent:
    """Identify candidate skill gaps against a specific job description."""

    def analyze(self, profile, career_analysis, job_analysis):
        if not profile:
            return {"status": "error", "message": "No candidate profile was provided."}
        if not job_analysis:
            return {"status": "error", "message": "No job analysis was provided."}

        schema = {
            "type": "object",
            "properties": {
                "current_skills": {"type": "array", "items": {"type": "string"}},
                "required_skill_areas": {"type": "array", "items": {"type": "string"}},
                "skill_gaps": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "skill": {"type": "string"},
                            "importance": {"type": "string"},
                            "reason": {"type": "string"},
                            "recommended_action": {"type": "string"}
                        },
                        "required": ["skill", "importance", "reason", "recommended_action"]
                    }
                },
                "strength_areas": {"type": "array", "items": {"type": "string"}},
                "overall_assessment": {"type": "string"}
            },
            "required": ["current_skills", "required_skill_areas", "skill_gaps", "strength_areas", "overall_assessment"]
        }

        prompt = f"""
You are the Job-Specific Skill Gap Agent in an Agentic AI-Based Autonomous Career Intelligence and Decision Support System.

Identify the candidate's development gaps specifically for the selected job.

CANDIDATE PROFILE:
{profile}

CAREER PATH CONTEXT:
{career_analysis}

ANALYZED JOB DESCRIPTION:
{job_analysis}

RULES:
1. Use the candidate profile as evidence of demonstrated capabilities.
2. Use the analyzed job description as the primary reference for job requirements.
3. Use career path context only as supporting context.
4. Do not use a hardcoded career-to-skill mapping.
5. Do not perform simple keyword subtraction.
6. Do not claim a capability is missing merely because an exact keyword is absent; reason about the evidence and level of demonstrated experience.
7. Distinguish required skills from preferred skills when determining importance.
8. Do not invent candidate experience, certifications, or skills.
9. A development gap means a job-relevant capability that is required or useful for the selected job but is not sufficiently demonstrated by the candidate evidence.
10. Keep importance qualitative: High, Medium, or Low.
11. Recommend practical actions that would help demonstrate the missing capability.
12. Return only the requested structured JSON.
"""

        try:
            result = gemini_service.generate_json(prompt, schema)
            return {"status": "success", "skill_gap": result}
        except Exception as exc:
            return {"status": "error", "message": str(exc)}


job_skill_gap_agent = JobSkillGapAgent()
