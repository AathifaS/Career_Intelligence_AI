from app.services.llm_service import gemini_service


class SimulationAgent:
    """
    AI-based What-If / Career Simulation Agent.

    Evaluates a hypothetical career-development scenario without
    changing the candidate's actual profile or stored analysis.
    """

    def analyze(
        self,
        scenario,
        profile,
        skill_gap,
        career_analysis,
        job_analysis,
        alignment,
        decision,
        market_intelligence,
        roadmap,
    ):

        if not scenario or not scenario.strip():
            return {"status": "error", "message": "No what-if scenario was provided."}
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
            return {"status": "error", "message": "No decision analysis was provided."}
        if not market_intelligence:
            return {"status": "error", "message": "No market intelligence analysis was provided."}
        if not roadmap:
            return {"status": "error", "message": "No career roadmap was provided."}

        simulation_schema = {
            "type": "object",
            "properties": {
                "scenario": {"type": "string"},
                "scenario_interpretation": {"type": "string"},
                "current_state_summary": {"type": "string"},
                "hypothetical_state_summary": {"type": "string"},
                "skill_gap_changes": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "skill_or_capability": {"type": "string"},
                            "current_state": {"type": "string"},
                            "hypothetical_state": {"type": "string"},
                            "change_explanation": {"type": "string"}
                        },
                        "required": [
                            "skill_or_capability",
                            "current_state",
                            "hypothetical_state",
                            "change_explanation"
                        ]
                    }
                },
                "career_impact": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "job_impact": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "roadmap_changes": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "change": {"type": "string"},
                            "reason": {"type": "string"}
                        },
                        "required": ["change", "reason"]
                    }
                },
                "new_priorities": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "tradeoffs_or_limitations": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "simulation_summary": {"type": "string"}
            },
            "required": [
                "scenario",
                "scenario_interpretation",
                "current_state_summary",
                "hypothetical_state_summary",
                "skill_gap_changes",
                "career_impact",
                "job_impact",
                "roadmap_changes",
                "new_priorities",
                "tradeoffs_or_limitations",
                "simulation_summary"
            ]
        }

        prompt = f"""
You are the What-If / Career Simulation Agent in an
Agentic AI-Based Autonomous Career Intelligence
and Decision Support System.

Your task is to evaluate a hypothetical change to the
candidate's career-development situation.

The user has provided this scenario:
-------------------------
{scenario}
-------------------------

Use the supplied analyses as the baseline state.

IMPORTANT RULES:
1. This is a hypothetical simulation, not a factual prediction.
2. Do not modify the candidate's actual profile.
3. Do not claim the simulated change has actually happened.
4. Compare the current state with the hypothetical state.
5. Use evidence from the supplied candidate and agent analyses.
6. Do not use hardcoded career rules or keyword matching.
7. Reason semantically about capabilities and dependencies.
8. Do not invent candidate experience or completed learning.
9. If the scenario is ambiguous, state the interpretation used.
10. Do not fabricate salaries, employment probabilities, market statistics,
    or hiring outcomes.
11. Do not guarantee that the hypothetical change produces an outcome.
12. Explain tradeoffs and limitations where relevant.
13. Career goal and selected job are separate concepts. Do not silently
    replace the candidate's career direction with the selected job.
14. Treat market intelligence as contextual evidence, not a guarantee.
15. Return the result according to the provided JSON schema.

CANDIDATE PROFILE
=========================
{profile}

SKILL GAP ANALYSIS
=========================
{skill_gap}

CAREER PATH ANALYSIS
=========================
{career_analysis}

JOB INTELLIGENCE ANALYSIS
=========================
{job_analysis}

CAREER-JOB ALIGNMENT
=========================
{alignment}

DECISION ENGINE
=========================
{decision}

MARKET INTELLIGENCE
=========================
{market_intelligence}

CURRENT CAREER ROADMAP
=========================
{roadmap}

Analyze the scenario and provide:
- What the scenario means
- Current state
- Hypothetical state
- Skill-gap changes
- Career-direction impact
- Selected-job impact
- Roadmap changes
- New development priorities
- Tradeoffs or limitations
- Overall simulation summary
"""

        try:
            simulation = gemini_service.generate_json(
                prompt,
                simulation_schema
            )
            return {
                "status": "success",
                "simulation": simulation
            }
        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }


simulation_agent = SimulationAgent()
