from app.services.llm_service import gemini_service
from app.rag.retriever import career_knowledge_retriever


class CareerPathAgent:
    """
    RAG-enhanced Career Path Analysis Agent.

    Uses semantic retrieval to obtain relevant career
    knowledge and then uses Gemini to reason about
    suitable career directions for the candidate.
    """

    def analyze(self, profile, skill_gap):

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

        # ----------------------------------------
        # STEP 1: Build a retrieval query
        # ----------------------------------------

        retrieval_query = f"""
Candidate career interests:
{profile.get("career_interests", [])}

Candidate technical skills:
{profile.get("technical_skills", [])}

Candidate education:
{profile.get("education", [])}

Candidate projects:
{profile.get("projects", [])}

Identified skill gaps:
{skill_gap.get("skill_gaps", [])}

Find career-development knowledge relevant to
this candidate's possible career directions,
required capabilities, and development areas.
"""

        # ----------------------------------------
        # STEP 2: Retrieve relevant career knowledge
        # ----------------------------------------

        try:

            retrieved_knowledge = (
                career_knowledge_retriever.retrieve(
                    retrieval_query,
                    top_k=3
                )
            )

        except Exception as e:

            return {
                "status": "error",
                "message": (
                    "Career knowledge retrieval failed: "
                    + str(e)
                )
            }

        if not retrieved_knowledge:

            return {
                "status": "error",
                "message": (
                    "No relevant career knowledge "
                    "was retrieved."
                )
            }

        # ----------------------------------------
        # STEP 3: Prepare retrieved context
        # ----------------------------------------

        context_parts = []

        for index, item in enumerate(
            retrieved_knowledge,
            start=1
        ):

            context_parts.append(
                f"""
CAREER KNOWLEDGE SOURCE {index}

Similarity:
{item["similarity"]}

Content:
{item["text"]}
"""
            )

        retrieved_context = "\n".join(
            context_parts
        )

        # ----------------------------------------
        # STEP 4: Structured Gemini output schema
        # ----------------------------------------

        career_schema = {
            "type": "object",
            "properties": {

                "career_paths": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {

                            "career_title": {
                                "type": "string"
                            },

                            "fit_explanation": {
                                "type": "string"
                            },

                            "supporting_skills": {
                                "type": "array",
                                "items": {
                                    "type": "string"
                                }
                            },

                            "development_areas": {
                                "type": "array",
                                "items": {
                                    "type": "string"
                                }
                            },

                            "career_outlook": {
                                "type": "string"
                            }
                        },

                        "required": [
                            "career_title",
                            "fit_explanation",
                            "supporting_skills",
                            "development_areas",
                            "career_outlook"
                        ]
                    }
                },

                "career_direction_summary": {
                    "type": "string"
                }
            },

            "required": [
                "career_paths",
                "career_direction_summary"
            ]
        }

        # ----------------------------------------
        # STEP 5: Gemini reasoning with RAG context
        # ----------------------------------------

        prompt = f"""
You are the Career Path Analysis Agent in an
Agentic AI-Based Autonomous Career Intelligence
and Decision Support System.

Your task is to identify realistic career directions
for the candidate using AI reasoning grounded in
retrieved career knowledge.

You are given:

1. Candidate Profile
2. Skill Gap Analysis
3. Retrieved Career Knowledge

IMPORTANT RULES:

1. Use the retrieved career knowledge as supporting
   evidence.
2. Do not blindly copy the retrieved knowledge.
3. Reason about the candidate using their actual
   profile and skill-gap information.
4. Do not use a hardcoded career list.
5. Do not use predefined career-to-skill mappings.
6. Do not perform simple keyword matching.
7. Compare concepts and capabilities semantically.
8. Do not invent candidate experience.
9. Do not claim that the candidate has a skill unless
   the profile provides evidence.
10. Clearly distinguish existing supporting skills
    from development areas.
11. Consider the candidate's education, skills,
    projects, experience, certifications, strengths,
    improvement areas, and career interests.
12. Consider the identified skill gaps.
13. Identify multiple plausible career directions
    when supported by the available evidence.
14. Do not assume that there is only one correct
    career direction.
15. Explain why each career direction is relevant.
16. Do not fabricate salary figures.
17. Do not fabricate employment probabilities.
18. Do not fabricate market statistics.
19. Career outlook must remain qualitative.
20. If the retrieved knowledge is insufficient for
    a specific conclusion, state the limitation
    rather than inventing information.
21. Return the result according to the provided
    JSON schema.

CANDIDATE PROFILE
=========================

{profile}


SKILL GAP ANALYSIS
=========================

{skill_gap}


RETRIEVED CAREER KNOWLEDGE
=========================

{retrieved_context}


For every career direction provide:

- Career title
- Why it fits the candidate
- Existing supporting skills
- Development areas
- Qualitative career outlook

Finally provide an overall summary of the
candidate's career direction.

Use the retrieved knowledge as evidence, while
performing your own contextual reasoning about
the candidate.
"""

        # ----------------------------------------
        # STEP 6: Generate structured result
        # ----------------------------------------

        try:

            career_analysis = (
                gemini_service.generate_json(
                    prompt,
                    career_schema
                )
            )

            return {
                "status": "success",
                "career_analysis": career_analysis,
                "retrieved_knowledge": retrieved_knowledge
            }

        except Exception as e:

            return {
                "status": "error",
                "message": str(e)
            }


career_path_agent = CareerPathAgent()