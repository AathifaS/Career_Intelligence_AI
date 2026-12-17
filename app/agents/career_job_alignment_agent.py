from app.services.llm_service import gemini_service


class CareerJobAlignmentAgent:
    """
    AI-based Career-Job Alignment Agent.

    Uses Gemini to semantically compare the candidate's
    profile with the requirements of a specific job.
    """

    def analyze(
        self,
        profile,
        skill_gap,
        career_analysis,
        job_analysis
    ):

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
                "message": "No job analysis was provided."
            }

        alignment_schema = {
            "type": "object",
            "properties": {
                "job_title": {
                    "type": "string"
                },
                "matching_capabilities": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "capability": {
                                "type": "string"
                            },
                            "candidate_evidence": {
                                "type": "string"
                            },
                            "job_requirement": {
                                "type": "string"
                            },
                            "explanation": {
                                "type": "string"
                            }
                        },
                        "required": [
                            "capability",
                            "candidate_evidence",
                            "job_requirement",
                            "explanation"
                        ]
                    }
                },
                "development_gaps": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "capability": {
                                "type": "string"
                            },
                            "job_requirement": {
                                "type": "string"
                            },
                            "candidate_status": {
                                "type": "string"
                            },
                            "explanation": {
                                "type": "string"
                            }
                        },
                        "required": [
                            "capability",
                            "job_requirement",
                            "candidate_status",
                            "explanation"
                        ]
                    }
                },
                "relevant_strengths": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "alignment_summary": {
                    "type": "string"
                },
                "development_priority": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                }
            },
            "required": [
                "job_title",
                "matching_capabilities",
                "development_gaps",
                "relevant_strengths",
                "alignment_summary",
                "development_priority"
            ]
        }

        prompt = f"""
You are the Career-Job Alignment Agent in an
Agentic AI-Based Autonomous Career Intelligence
and Decision Support System.

Your task is to semantically compare a candidate's
background with a specific job description.

You are given four sources of information:

1. Candidate Profile
2. Skill Gap Analysis
3. Career Path Analysis
4. Job Intelligence Analysis

Your job is to reason about how the candidate's
documented background relates to the requirements
of the specific job.

IMPORTANT RULES:

1. Do not use hardcoded matching rules.
2. Do not perform simple keyword matching.
3. Compare concepts and capabilities semantically.
4. Use evidence from the candidate profile.
5. Do not invent candidate experience.
6. Do not claim that a candidate has a capability
   unless the provided profile supports it.
7. Distinguish clearly between demonstrated
   capabilities and development gaps.
8. A skill being mentioned once does not automatically
   mean the candidate has advanced expertise.
9. Consider projects, education, experience,
   certifications, and demonstrated activities.
10. Use the Job Intelligence Analysis to understand
    the actual requirements of the role.
11. Use the Skill Gap Analysis to identify areas
    that may require development.
12. Use Career Path Analysis as additional context,
    but do not blindly accept its conclusions.
13. Do not fabricate an alignment percentage.
14. Do not predict whether the employer will hire
    the candidate.
15. Do not provide salary predictions.
16. Do not provide employment probabilities.
17. Clearly explain the reasoning behind the alignment.
18. Return the result according to the JSON schema.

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


Analyze the relationship between the candidate and
this specific job.

Identify:

- Capabilities that align with the job
- Evidence supporting each alignment
- Job requirements associated with those capabilities
- Development gaps
- Candidate status for each gap
- Relevant candidate strengths
- Priority areas for development
- Overall alignment explanation

Use careful semantic reasoning and remain grounded
in the information provided.
"""

        try:

            alignment = gemini_service.generate_json(
                prompt,
                alignment_schema
            )

            return {
                "status": "success",
                "alignment": alignment
            }

        except Exception as e:

            return {
                "status": "error",
                "message": str(e)
            }


career_job_alignment_agent = CareerJobAlignmentAgent()