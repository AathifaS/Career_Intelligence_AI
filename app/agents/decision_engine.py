from app.services.llm_service import gemini_service


class CareerDecisionEngine:
    """
    AI-based Career Decision Engine.

    Synthesizes candidate profile, job-specific skill gaps,
    career direction, selected job requirements, and
    career-job alignment to prioritize development actions.

    The priority ordering is determined by Gemini reasoning.
    No hardcoded skill ranking or rule-based sorting is used.
    """

    def analyze(
        self,
        profile,
        skill_gap,
        career_analysis,
        job_analysis,
        alignment
    ):

        required_inputs = {
            "profile": profile,
            "skill_gap": skill_gap,
            "career_analysis": career_analysis,
            "job_analysis": job_analysis,
            "alignment": alignment
        }

        for name, value in required_inputs.items():

            if not value:

                return {
                    "status": "error",
                    "message": (
                        f"No {name.replace('_', ' ')} "
                        "was provided."
                    )
                }

        decision_schema = {

            "type": "object",

            "properties": {

                "decision_summary": {
                    "type": "string"
                },

                "prioritized_actions": {

                    "type": "array",

                    "items": {

                        "type": "object",

                        "properties": {

                            "priority": {
                                "type": "integer"
                            },

                            "action": {
                                "type": "string"
                            },

                            "reason": {
                                "type": "string"
                            },

                            "related_skill_gap": {
                                "type": "string"
                            },

                            "career_relevance": {
                                "type": "string"
                            },

                            "job_relevance": {
                                "type": "string"
                            },

                            "learning_effort": {
                                "type": "string"
                            },

                            "expected_benefit": {
                                "type": "string"
                            }

                        },

                        "required": [

                            "priority",
                            "action",
                            "reason",
                            "related_skill_gap",
                            "career_relevance",
                            "job_relevance",
                            "learning_effort",
                            "expected_benefit"

                        ]
                    }
                },

                "immediate_focus": {
                    "type": "string"
                },

                "long_term_focus": {
                    "type": "string"
                }

            },

            "required": [

                "decision_summary",
                "prioritized_actions",
                "immediate_focus",
                "long_term_focus"

            ]
        }

        prompt = f"""
You are the Career Decision Engine in an
Agentic AI-Based Autonomous Career Intelligence
and Decision Support System.

Your task is to determine WHAT THE CANDIDATE SHOULD
PRIORITIZE NEXT based on the complete career-intelligence
analysis.

This is a reasoning task.

Do NOT simply copy the skill-gap list.

Do NOT sort skills using Python rules.

Do NOT use a hardcoded priority ranking.

The final ordering must come from your reasoning over
the candidate evidence, selected job, career direction,
market context when available, and development gaps.

==================================================
CANDIDATE PROFILE
==================================================

{profile}

==================================================
CAREER PATH INTELLIGENCE
==================================================

{career_analysis}

==================================================
SELECTED TARGET JOB
==================================================

{job_analysis}

==================================================
JOB-SPECIFIC SKILL GAP
==================================================

{skill_gap}

==================================================
CAREER-JOB ALIGNMENT
==================================================

{alignment}

==================================================
PRIORITIZATION REASONING
==================================================

For every possible development action, consider:

1. Career relevance
   - How strongly does the action support the candidate's
     broader career direction?

2. Job relevance
   - How strongly does the action relate to the selected
     target job?

3. Skill deficiency
   - How significant is the demonstrated development gap?

4. Requirement importance
   - Is the capability required, preferred, or merely useful
     for the selected job?

5. Market relevance
   - When supported by the supplied evidence, consider
     whether the capability has current market relevance.

6. Learning effort
   - Consider how difficult or time-consuming the action
     would reasonably be.

7. Expected benefit
   - Consider how much the action could improve the
     candidate's readiness and ability to demonstrate
     the capability.

==================================================
DEVELOPMENT PRIORITY ORDER
==================================================

The final prioritized list should generally reason through
the following categories:

1. High-priority skills or capabilities required by the
   selected target job and currently insufficiently
   demonstrated.

2. Important missing technical skills that strongly affect
   readiness for the target role.

3. Tools, frameworks, platforms, or engineering practices
   needed to perform the target role effectively.

4. Supporting or secondary capabilities that improve
   readiness but are less urgent.

5. Soft skills, communication, collaboration, or business
   capabilities when they are relevant to the role.

IMPORTANT:

This is NOT a rigid sorting rule.

If the evidence shows that a supporting capability is more
important than another category, use your reasoning and
explain why.

The selected job description is the primary reference for
job-specific priority.

The candidate's broader career direction must also be
considered.

==================================================
ACTION QUALITY
==================================================

Each prioritized action must:

- describe a concrete development action
- connect to a real development gap or requirement
- explain why it matters
- identify the related skill gap
- explain career relevance
- explain job relevance
- estimate learning effort qualitatively
- explain expected benefit

Do not invent candidate experience.

Do not claim the candidate lacks a skill merely because
a keyword is absent.

Do not claim a technology is universally required.

Do not fabricate salaries, hiring probabilities, or
employment guarantees.

Use qualitative learning effort such as:

- Low
- Medium
- High

Keep the number of prioritized actions focused and useful.
Prefer the most important actions rather than repeating
every minor gap.

Priority numbers must start at 1 and increase sequentially.

==================================================
IMMEDIATE AND LONG-TERM FOCUS
==================================================

Immediate Focus:

Identify the most important action or small group of actions
the candidate should work on first.

Long-Term Focus:

Identify the broader capability development direction that
supports the candidate's career goal.

==================================================
IMPORTANT ARCHITECTURE RULE
==================================================

The Decision Engine comes AFTER:

Candidate Profile
→ Career Path Intelligence
→ Target Job
→ Job-Specific Skill Gap
→ Career-Job Alignment
→ Decision Engine

Therefore, the decision must be specific to the selected
target job while remaining consistent with the broader
career direction.

Return only the requested structured JSON.
"""

        try:

            result = gemini_service.generate_json(
                prompt,
                decision_schema
            )

            return {
                "status": "success",
                "decision": result
            }

        except Exception as exc:

            return {
                "status": "error",
                "message": str(exc)
            }


decision_engine = CareerDecisionEngine()