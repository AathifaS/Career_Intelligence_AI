from app.services.llm_service import gemini_service


class CareerRoadmapAgent:
    """
    AI-based Career Roadmap Agent.

    Uses Gemini to synthesize the candidate profile, skill gaps,
    career directions, selected-job requirements, alignment,
    decision priorities, and current market evidence into a
    personalized development roadmap.
    """

    def generate(
        self,
        profile,
        skill_gap,
        career_analysis,
        job_analysis,
        alignment,
        decision,
        market_intelligence,
    ):

        if not profile:
            return {"status": "error", "message": "No candidate profile was provided."}
        if not skill_gap:
            return {"status": "error", "message": "No skill gap analysis was provided."}
        if not career_analysis:
            return {"status": "error", "message": "No career path analysis was provided."}
        if not job_analysis:
            return {"status": "error", "message": "No job intelligence analysis was provided."}
        if not alignment:
            return {"status": "error", "message": "No career-job alignment analysis was provided."}
        if not decision:
            return {"status": "error", "message": "No career decision analysis was provided."}
        if not market_intelligence:
            return {"status": "error", "message": "No market intelligence analysis was provided."}

        roadmap_schema = {
            "type": "object",
            "properties": {
                "career_goal_context": {"type": "string"},
                "selected_job_context": {"type": "string"},
                "roadmap_summary": {"type": "string"},
                "roadmap_steps": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "step": {"type": "integer"},
                            "phase": {"type": "string"},
                            "skill_or_capability": {"type": "string"},
                            "why_now": {"type": "string"},
                            "career_connection": {"type": "string"},
                            "job_connection": {"type": "string"},
                            "learning_objective": {"type": "string"},
                            "practical_activity": {"type": "string"},
                            "expected_outcome": {"type": "string"},
                            "learning_effort": {"type": "string"},
                            "prerequisites": {
                                "type": "array",
                                "items": {"type": "string"}
                            }
                        },
                        "required": [
                            "step",
                            "phase",
                            "skill_or_capability",
                            "why_now",
                            "career_connection",
                            "job_connection",
                            "learning_objective",
                            "practical_activity",
                            "expected_outcome",
                            "learning_effort",
                            "prerequisites"
                        ]
                    }
                },
                "immediate_roadmap": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "short_term_roadmap": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "long_term_roadmap": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "roadmap_limitations": {
                    "type": "array",
                    "items": {"type": "string"}
                }
            },
            "required": [
                "career_goal_context",
                "selected_job_context",
                "roadmap_summary",
                "roadmap_steps",
                "immediate_roadmap",
                "short_term_roadmap",
                "long_term_roadmap",
                "roadmap_limitations"
            ]
        }

        prompt = f"""
You are the Career Roadmap Agent in an
Agentic AI-Based Autonomous Career Intelligence
and Decision Support System.

Your task is to create a personalized, explainable career-development
roadmap by synthesizing all available analyses.

IMPORTANT ARCHITECTURE RULES:

1. Do not use hardcoded career-to-skill mappings.
2. Do not use a predefined roadmap template as the source of decisions.
3. Do not simply repeat the skill-gap list.
4. Reason over the supplied evidence and determine a sensible sequence.
5. Use the Decision Engine priorities as important evidence for ordering.
6. Use Market Intelligence only for supported current market context.
7. Do not invent market statistics, salaries, employment probabilities,
   employer requirements, or certifications.
8. Do not claim the candidate has a capability unless the profile supports it.
9. Distinguish demonstrated capabilities from development areas.
10. A selected job is a specific target context; it must not automatically
    redefine the candidate's broader career goal or career direction.
11. Career connection should explain how a roadmap step supports the
    candidate's broader career direction.
12. Job connection should explain how the same step relates to the
    analyzed job, when relevant.
13. If the job is only partially relevant to a career direction, say so.
14. Do not guarantee employment or claim that completing the roadmap
    will result in a job.
15. Keep learning effort qualitative, such as Low, Medium, or High.
16. Include practical activities that can demonstrate the capability.
17. Respect prerequisites and sequence dependencies.
18. Keep the roadmap realistic for the candidate's documented background.
19. Use current market evidence only as supporting context, not as a
    replacement for candidate-specific reasoning.
20. State limitations when the available evidence is insufficient.
21. Return the result according to the provided JSON schema.

CANDIDATE PROFILE
=========================
{profile}

SKILL GAP ANALYSIS
=========================
{skill_gap}

CAREER PATH ANALYSIS
=========================
{career_analysis}

SELECTED JOB INTELLIGENCE
=========================
{job_analysis}

CAREER-JOB ALIGNMENT
=========================
{alignment}

CAREER DECISION ENGINE
=========================
{decision}

MARKET INTELLIGENCE
=========================
{market_intelligence}

Create a coherent development roadmap.

The roadmap should:
- preserve the candidate's broader career direction;
- use the selected job as a specific contextual target;
- address the most meaningful development needs first;
- connect actions to evidence from previous agents;
- include practical activities and measurable-style outcomes
  without inventing numeric guarantees;
- separate immediate, short-term, and long-term development;
- explain why the sequence makes sense.

For every roadmap step provide:
- step number
- phase
- skill or capability
- why it should be addressed at that point
- connection to broader career direction
- connection to selected job
- learning objective
- practical activity
- expected outcome
- qualitative learning effort
- prerequisites

Do not include salary targets, hiring probabilities, or unsupported
market claims.
"""

        try:
            roadmap = gemini_service.generate_json(
                prompt,
                roadmap_schema
            )

            return {
                "status": "success",
                "roadmap": roadmap
            }

        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }


career_roadmap_agent = CareerRoadmapAgent()
