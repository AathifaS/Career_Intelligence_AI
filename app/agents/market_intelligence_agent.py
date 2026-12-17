from app.services.llm_service import gemini_service


class MarketIntelligenceAgent:
    """
    AI-based Market Intelligence Agent.

    Uses Gemini with Google Search grounding to examine
    current career and technology information relevant to
    the candidate and selected job.
    """

    def analyze(self, profile, skill_gap, career_analysis, job_analysis):

        if not profile:
            return {
                "status": "error",
                "message": "No candidate profile was provided."
            }

        if not skill_gap:
            return {
                "status": "error",
                "message": "No skill gap analysis was provided."
            }

        if not career_analysis:
            return {
                "status": "error",
                "message": "No career path analysis was provided."
            }

        if not job_analysis:
            return {
                "status": "error",
                "message": "No job intelligence analysis was provided."
            }

        market_schema = {
            "type": "object",
            "properties": {
                "target_role": {"type": "string"},
                "market_overview": {"type": "string"},
                "in_demand_skill_areas": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "relevant_technologies": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "industry_trends": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "candidate_relevance": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "area": {"type": "string"},
                            "evidence": {"type": "string"},
                            "relevance": {"type": "string"}
                        },
                        "required": [
                            "area",
                            "evidence",
                            "relevance"
                        ]
                    }
                },
                "market_considerations": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "evidence_summary": {"type": "string"}
            },
            "required": [
                "target_role",
                "market_overview",
                "in_demand_skill_areas",
                "relevant_technologies",
                "industry_trends",
                "candidate_relevance",
                "market_considerations",
                "evidence_summary"
            ]
        }

        prompt = f"""
You are the Market Intelligence Agent in an
Agentic AI-Based Autonomous Career Intelligence
and Decision Support System.

Your task is to investigate CURRENT external information
about the career direction and the selected job using
Google Search grounding.

Use the provided candidate and job analyses as context,
but use current web evidence for market-related claims.

IMPORTANT RULES:

1. Use Google Search to retrieve current, verifiable
   information relevant to the target role.
2. Prefer authoritative sources, official technology
   documentation, reputable industry reports, professional
   organizations, and current job-market evidence.
3. Do not rely on a single webpage when multiple credible
   sources can support an important market observation.
4. Distinguish current evidence from interpretation.
5. Do not fabricate market statistics.
6. Do not fabricate salary figures.
7. Do not fabricate employment probabilities.
8. Do not predict whether the candidate will be hired.
9. Do not claim that a technology is universally required.
10. If evidence is mixed or limited, explicitly state that.
11. Keep market observations relevant to the selected role.
12. Relate market information to the candidate's skill gaps,
    but do not claim the candidate has a skill without evidence.
13. Do not use a hardcoded skill list.
14. Do not use predefined market rankings.
15. Do not invent employer requirements beyond the retrieved
    evidence and supplied job analysis.
16. Keep conclusions factual and appropriately qualified.
17. Return the result according to the provided JSON schema.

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

Investigate the current market context for this candidate's
relevant career direction and the selected job.

Return:
- Target role
- Current market overview
- In-demand skill areas supported by current evidence
- Relevant technologies supported by current evidence
- Current industry trends
- Candidate-specific relevance of those areas
- Important market considerations or limitations
- A concise evidence summary

Do not provide an overall score or ranking.
"""

        try:
            search_result = gemini_service.generate_json_with_search(
                prompt,
                market_schema
            )

            return {
                "status": "success",
                "market_intelligence": search_result["result"],
                "citations": search_result["citations"]
            }

        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }


market_intelligence_agent = MarketIntelligenceAgent()
