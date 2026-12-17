from app.services.llm_service import gemini_service


class SkillGapAgent:
    """
    AI-based Skill Gap Analysis Agent.

    Uses Gemini to semantically analyze the candidate profile
    and identify current skills, missing skills, priorities,
    and improvement recommendations.
    """

    def analyze(self, profile):

        if not profile:
            return {
                "status": "error",
                "message": "No candidate profile was provided."
            }

        skill_gap_schema = {
            "type": "object",
            "properties": {
                "current_skills": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "required_skill_areas": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "skill_gaps": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "skill": {
                                "type": "string"
                            },
                            "importance": {
                                "type": "string"
                            },
                            "reason": {
                                "type": "string"
                            },
                            "recommended_action": {
                                "type": "string"
                            }
                        },
                        "required": [
                            "skill",
                            "importance",
                            "reason",
                            "recommended_action"
                        ]
                    }
                },
                "strength_areas": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "overall_assessment": {
                    "type": "string"
                }
            },
            "required": [
                "current_skills",
                "required_skill_areas",
                "skill_gaps",
                "strength_areas",
                "overall_assessment"
            ]
        }

        prompt = f"""
You are the Skill Gap Analysis Agent in an
Agentic AI-Based Autonomous Career Intelligence
and Decision Support System.

Your task is to analyze the candidate profile and
identify meaningful skill gaps using AI reasoning.

IMPORTANT RULES:

1. Use the candidate profile as the primary evidence.
2. Do NOT use a predefined hardcoded skill list.
3. Do NOT perform simple keyword matching.
4. Understand the candidate's skills from their
   education, projects, experience, certifications,
   career interests, and other available context.
5. Infer relevant skill areas from the candidate's
   stated career interests and background.
6. Do not invent skills that the candidate already has.
7. Do not claim that a skill is missing if the profile
   already provides reasonable evidence of that skill.
8. Identify skill areas that would reasonably strengthen
   the candidate's preparation for their career interests.
9. Explain WHY each identified gap matters.
10. Give a practical recommended action for each gap.
11. Importance must be expressed as:
    "High", "Medium", or "Low".
12. Return the result according to the provided JSON schema.
13. Keep the analysis specific to this candidate.

CANDIDATE PROFILE:

-------------------------
{profile}
-------------------------

Analyze the candidate and return:

- Current skills
- Required skill areas
- Skill gaps
- Importance of each gap
- Reason for each gap
- Recommended action for each gap
- Strength areas
- Overall assessment
"""

        try:
            skill_gap = gemini_service.generate_json(
                prompt,
                skill_gap_schema
            )

            return {
                "status": "success",
                "skill_gap": skill_gap
            }

        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }


skill_gap_agent = SkillGapAgent()