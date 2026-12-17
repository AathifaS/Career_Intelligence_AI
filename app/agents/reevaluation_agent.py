from app.services.llm_service import gemini_service


class ReEvaluationAgent:
    """
    AI-based Re-evaluation Agent.

    Compares the current career-intelligence state with new
    information and explains what should be reconsidered.
    The stored candidate profile is not modified automatically.
    """

    def analyze(
        self,
        new_information,
        profile,
        skill_gap,
        career_analysis,
        job_analysis,
        alignment,
        decision,
        market_intelligence,
        roadmap,
    ):
        if not new_information or not new_information.strip():
            return {"status": "error", "message": "No new information was provided."}

        required = {
            "profile": profile,
            "skill_gap": skill_gap,
            "career_analysis": career_analysis,
            "job_analysis": job_analysis,
            "alignment": alignment,
            "decision": decision,
            "market_intelligence": market_intelligence,
            "roadmap": roadmap,
        }
        for name, value in required.items():
            if not value:
                return {"status": "error", "message": f"No {name.replace('_', ' ')} was provided."}

        schema = {
            "type": "object",
            "properties": {
                "new_information": {"type": "string"},
                "information_interpretation": {"type": "string"},
                "changed_areas": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "area": {"type": "string"},
                            "previous_state": {"type": "string"},
                            "updated_view": {"type": "string"},
                            "reason_for_change": {"type": "string"},
                        },
                        "required": ["area", "previous_state", "updated_view", "reason_for_change"],
                    },
                },
                "unchanged_areas": {"type": "array", "items": {"type": "string"}},
                "updated_skill_gaps": {"type": "array", "items": {"type": "string"}},
                "updated_career_considerations": {"type": "array", "items": {"type": "string"}},
                "updated_job_considerations": {"type": "array", "items": {"type": "string"}},
                "updated_priorities": {"type": "array", "items": {"type": "string"}},
                "roadmap_adjustments": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "adjustment": {"type": "string"},
                            "reason": {"type": "string"},
                        },
                        "required": ["adjustment", "reason"],
                    },
                },
                "recommended_next_action": {"type": "string"},
                "re_evaluation_summary": {"type": "string"},
                "limitations": {"type": "array", "items": {"type": "string"}},
            },
            "required": [
                "new_information",
                "information_interpretation",
                "changed_areas",
                "unchanged_areas",
                "updated_skill_gaps",
                "updated_career_considerations",
                "updated_job_considerations",
                "updated_priorities",
                "roadmap_adjustments",
                "recommended_next_action",
                "re_evaluation_summary",
                "limitations",
            ],
        }

        prompt = f"""
You are the Re-evaluation Agent in an Agentic AI-Based Autonomous
Career Intelligence and Decision Support System.

Your task is to evaluate whether NEW INFORMATION changes the
candidate's existing career analysis.

NEW INFORMATION
=========================
{new_information}

CURRENT CANDIDATE PROFILE
=========================
{profile}

CURRENT SKILL GAP ANALYSIS
=========================
{skill_gap}

CURRENT CAREER PATH ANALYSIS
=========================
{career_analysis}

CURRENT JOB INTELLIGENCE
=========================
{job_analysis}

CURRENT CAREER-JOB ALIGNMENT
=========================
{alignment}

CURRENT DECISION ANALYSIS
=========================
{decision}

CURRENT MARKET INTELLIGENCE
=========================
{market_intelligence}

CURRENT CAREER ROADMAP
=========================
{roadmap}

IMPORTANT RULES:
1. Treat the supplied analyses as the previous state.
2. Treat the new information as hypothetical/currently provided evidence,
   not as something independently verified.
3. Do not silently modify the actual candidate profile.
4. Do not assume that every new fact changes the analysis.
5. Identify what genuinely changes and what remains unchanged.
6. Use semantic reasoning rather than hardcoded if/else rules.
7. Do not use keyword matching as the primary method.
8. Do not invent skills, experience, qualifications, market facts, or job requirements.
9. Do not fabricate numerical scores, employment probabilities, salaries, or guarantees.
10. Explain why a change follows from the new information.
11. If the new information is ambiguous or insufficient, state that limitation.
12. Keep career direction and the selected job conceptually separate.
13. Recommend what should be rechecked or updated next, rather than pretending
    that downstream analyses have already been regenerated.
14. Return the result according to the provided JSON schema.

Compare the previous state with the information supplied by the user and
produce a transparent re-evaluation.
"""

        try:
            result = gemini_service.generate_json(prompt, schema)
            return {"status": "success", "reevaluation": result}
        except Exception as e:
            return {"status": "error", "message": str(e)}


reevaluation_agent = ReEvaluationAgent()
