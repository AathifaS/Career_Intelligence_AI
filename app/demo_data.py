"""
Demo/Test data for the Career Intelligence AI application.

IMPORTANT:
This file contains illustrative fixture data only.
It is NOT used by the real AI agents and does not replace
Gemini, RAG, semantic reasoning, or market intelligence.
It exists only to test the Streamlit UI and downstream flow
when live Gemini quota is unavailable.
"""


DEMO_DATA = {
    "resume_text": (
        "DEMO RESUME\n\n"
        "Education: Master's degree in Artificial Intelligence and Machine Learning.\n"
        "Technical skills: Python, Machine Learning, Deep Learning, SQL, Streamlit, OCR.\n"
        "Projects: Smart Invoice Information Extractor; Crop Yield Prediction; "
        "Advertising Spend and Sales Prediction.\n"
        "Career interest: Artificial Intelligence and Machine Learning careers."
    ),

    "profile": {
        "candidate_name": "Demo Candidate",
        "education": [
            "Master's degree in Artificial Intelligence and Machine Learning"
        ],
        "technical_skills": [
            "Python",
            "Machine Learning",
            "Deep Learning",
            "SQL",
            "Streamlit",
            "Optical Character Recognition"
        ],
        "soft_skills": [],
        "projects": [
            "Smart Invoice Information Extractor using OCR",
            "Crop Yield Prediction using Machine Learning",
            "Advertising Spend and Sales Prediction"
        ],
        "experience": [],
        "certifications": [],
        "strengths": [
            "Machine learning project experience",
            "Applied AI development",
            "Python-based technical work"
        ],
        "improvement_areas": [
            "Production deployment",
            "MLOps practices",
            "Software engineering for production AI systems"
        ],
        "career_interests": [
            "Artificial Intelligence and Machine Learning careers"
        ]
    },

    "skill_gap": {
        "current_skills": [
            "Python",
            "Machine Learning",
            "Deep Learning",
            "SQL",
            "Streamlit",
            "Optical Character Recognition"
        ],
        "required_skill_areas": [
            "Machine learning model development",
            "Model deployment",
            "MLOps",
            "Software engineering for AI",
            "Cloud-based AI systems"
        ],
        "skill_gaps": [
            {
                "skill": "MLOps and model deployment",
                "importance": "High",
                "reason": "The candidate has machine learning project experience but limited evidence of production deployment and operational ML practices.",
                "recommended_action": "Build and deploy an end-to-end ML service using an API, containerization, and basic model monitoring."
            },
            {
                "skill": "Software engineering for AI",
                "importance": "High",
                "reason": "Production AI roles commonly require maintainable, tested, version-controlled applications.",
                "recommended_action": "Strengthen Git, testing, API development, code organization, and deployment practices through a project."
            },
            {
                "skill": "Cloud and scalable AI infrastructure",
                "importance": "Medium",
                "reason": "Cloud deployment is a useful development area for moving ML projects beyond local experimentation.",
                "recommended_action": "Deploy one machine learning application to a cloud platform and document the architecture."
            }
        ],
        "strength_areas": [
            "Python and machine learning foundations",
            "Applied AI project experience",
            "Data-oriented project work"
        ],
        "overall_assessment": (
            "The candidate has a solid academic and project foundation in AI and machine learning. "
            "The main development areas concern productionization, software engineering, and deployment."
        )
    },

    "career_analysis": {
        "career_paths": [
            {
                "career_title": "Machine Learning Engineer",
                "fit_explanation": "The candidate's machine learning, Python, SQL, and applied project background provide a relevant foundation.",
                "supporting_skills": ["Python", "Machine Learning", "SQL", "Deep Learning"],
                "development_areas": ["MLOps", "Model deployment", "Software engineering"],
                "career_outlook": "The role direction is consistent with the candidate's stated AI/ML interests and current technical foundation."
            },
            {
                "career_title": "Computer Vision / AI Solutions Engineer",
                "fit_explanation": "The candidate has OCR-related project experience and a broader AI/ML academic background.",
                "supporting_skills": ["Optical Character Recognition", "Python", "Machine Learning", "Deep Learning"],
                "development_areas": ["Computer vision systems", "Deep learning frameworks", "Production deployment"],
                "career_outlook": "This is a plausible specialization direction supported by the candidate's project background."
            }
        ],
        "career_direction_summary": (
            "The candidate's current background supports AI/ML-oriented career development, "
            "with machine learning engineering and applied computer vision as plausible directions."
        )
    },

    "retrieved_knowledge": [
        {
            "similarity": 0.7731,
            "text": "MLOPS\nMLOps focuses on applying software engineering and operational practices to machine learning systems."
        },
        {
            "similarity": 0.7504,
            "text": "MACHINE LEARNING ENGINEER\nA Machine Learning Engineer typically works on developing, training, evaluating, deploying, and maintaining machine learning systems."
        },
        {
            "similarity": 0.7482,
            "text": "SOFTWARE ENGINEERING FOR AI\nAI applications often require software engineering skills in addition to machine learning knowledge."
        }
    ],

    "job_analysis": {
        "job_title": "Machine Learning Engineer",
        "role_summary": "Develop, deploy, and maintain machine learning solutions for real-world applications.",
        "required_skills": [
            "Python",
            "Machine learning",
            "Data preprocessing",
            "Feature engineering",
            "SQL",
            "Model evaluation",
            "Git"
        ],
        "preferred_skills": [
            "PyTorch or TensorFlow",
            "Docker",
            "AWS or Google Cloud",
            "MLflow",
            "FastAPI"
        ],
        "responsibilities": [
            "Develop and train machine learning models",
            "Preprocess and analyze datasets",
            "Evaluate models",
            "Deploy models into production",
            "Build APIs for model serving",
            "Monitor model performance"
        ],
        "qualifications": [
            "Degree in Computer Science, AI, ML, Data Science, or related field"
        ],
        "experience_requirements": [
            "Academic projects, internships, research, or professional ML experience"
        ],
        "tools_and_technologies": [
            "Python",
            "SQL",
            "Git",
            "PyTorch/TensorFlow",
            "Docker",
            "Cloud platforms",
            "FastAPI",
            "MLflow"
        ],
        "important_competencies": [
            "Machine learning development",
            "Software engineering",
            "Model deployment",
            "Problem solving",
            "Collaboration"
        ]
    },

    "alignment": {
        "job_title": "Machine Learning Engineer",
        "matching_capabilities": [
            {
                "capability": "Python and machine learning development",
                "candidate_evidence": "The profile documents Python, machine learning, and multiple ML projects.",
                "job_requirement": "Strong Python programming and machine learning development.",
                "explanation": "The candidate's academic and project background directly supports this requirement."
            },
            {
                "capability": "Data-oriented ML work",
                "candidate_evidence": "Projects include crop yield prediction and advertising spend/sales prediction.",
                "job_requirement": "Data preprocessing, feature engineering, and model evaluation.",
                "explanation": "The projects provide evidence of applied predictive modeling, although the exact depth of each practice would need further verification."
            }
        ],
        "development_gaps": [
            {
                "capability": "Production model deployment",
                "job_requirement": "Deploy and maintain machine learning models in production.",
                "candidate_status": "Limited evidence in the provided profile.",
                "explanation": "The profile demonstrates ML projects but does not provide strong evidence of production deployment."
            },
            {
                "capability": "MLOps and cloud tooling",
                "job_requirement": "Docker, cloud platforms, MLflow, and operational ML practices are preferred.",
                "candidate_status": "Not demonstrated in the provided profile.",
                "explanation": "These tools are not supported by the current profile evidence."
            }
        ],
        "relevant_strengths": [
            "Python",
            "Machine learning",
            "Deep learning",
            "SQL",
            "Applied AI projects"
        ],
        "alignment_summary": (
            "The candidate demonstrates a relevant academic and project foundation for the selected ML Engineer role. "
            "The main development needs concern production deployment, MLOps, and software engineering practices."
        ),
        "development_priority": [
            "Production ML deployment",
            "MLOps and cloud practices",
            "Software engineering and testing"
        ]
    },

    "decision": {
        "decision_summary": (
            "The available evidence suggests focusing first on productionizing machine learning work, "
            "followed by MLOps and software engineering practices."
        ),
        "prioritized_actions": [
            {
                "priority": 1,
                "action": "Build and deploy an end-to-end machine learning application",
                "reason": "This directly addresses the largest transition from academic projects to production-oriented ML work.",
                "related_skill_gap": "MLOps and model deployment",
                "career_relevance": "Directly supports machine learning engineering development.",
                "job_relevance": "Matches the role's deployment and model-serving responsibilities.",
                "learning_effort": "Medium",
                "expected_benefit": "Provides practical evidence of taking an ML model toward deployment."
            },
            {
                "priority": 2,
                "action": "Learn Docker, API serving, and basic model monitoring",
                "reason": "These capabilities strengthen the production workflow around ML models.",
                "related_skill_gap": "MLOps and model deployment",
                "career_relevance": "Supports production AI engineering.",
                "job_relevance": "Connects to Docker, FastAPI, and monitoring expectations.",
                "learning_effort": "Medium",
                "expected_benefit": "Improves practical deployment capability."
            },
            {
                "priority": 3,
                "action": "Strengthen Git, testing, and software engineering practices",
                "reason": "Maintainable AI applications require more than model-building skills.",
                "related_skill_gap": "Software engineering for AI",
                "career_relevance": "Supports sustainable AI application development.",
                "job_relevance": "Matches version-control and software-development expectations.",
                "learning_effort": "Medium",
                "expected_benefit": "Improves code quality and project reliability."
            }
        ],
        "immediate_focus": "Productionize one machine learning project.",
        "long_term_focus": "Develop stronger MLOps, cloud, and software engineering capability."
    },

    "market_intelligence": {
        "target_role": "Machine Learning Engineer",
        "market_overview": (
            "Demo fixture only: current market intelligence would normally be generated from "
            "fresh external evidence and should not be treated as live market data."
        ),
        "in_demand_skill_areas": [
            "Machine learning",
            "Python",
            "Model deployment",
            "MLOps",
            "Cloud and production AI"
        ],
        "relevant_technologies": [
            "Python",
            "Docker",
            "FastAPI",
            "PyTorch/TensorFlow",
            "Cloud platforms",
            "MLflow"
        ],
        "industry_trends": [
            "Increasing emphasis on production-ready AI systems",
            "Integration of machine learning with software engineering workflows"
        ],
        "candidate_relevance": [
            {
                "area": "Production deployment",
                "evidence": "The selected role emphasizes deployment and maintenance.",
                "relevance": "This is a useful development area given the candidate's project-focused background."
            }
        ],
        "market_considerations": [
            "Live market claims should be generated from current external sources.",
            "This demo result is illustrative and is not a current market measurement."
        ],
        "evidence_summary": "Illustrative demo evidence only; no live web sources are attached."
    },

    "roadmap": {
        "career_goal_context": "Build toward AI and machine learning engineering careers.",
        "selected_job_context": "Use the selected Machine Learning Engineer JD as a concrete development reference.",
        "roadmap_summary": (
            "Start with productionizing an ML project, then strengthen MLOps, software engineering, "
            "and cloud deployment capability."
        ),
        "roadmap_steps": [
            {
                "step": 1,
                "skill_or_capability": "Production ML deployment",
                "phase": "Immediate",
                "why_now": "It addresses the most important transition from project work to deployable ML systems.",
                "career_connection": "Supports machine learning engineering.",
                "job_connection": "Matches deployment and model-serving responsibilities.",
                "learning_objective": "Understand how to package and serve an ML model.",
                "practical_activity": "Deploy one existing ML project through an API.",
                "expected_outcome": "A working deployable ML application.",
                "effort": "Medium",
                "prerequisites": "Existing Python and ML project experience."
            },
            {
                "step": 2,
                "skill_or_capability": "MLOps and containerization",
                "phase": "Short-term",
                "why_now": "It builds directly on the deployment project.",
                "career_connection": "Supports reliable ML operations.",
                "job_connection": "Connects to Docker, MLflow, and production workflows.",
                "learning_objective": "Understand reproducibility and operational ML practices.",
                "practical_activity": "Containerize the ML API and add basic experiment/model tracking.",
                "expected_outcome": "A reproducible ML service.",
                "effort": "Medium",
                "prerequisites": "Basic API and deployment knowledge."
            },
            {
                "step": 3,
                "skill_or_capability": "Cloud and software engineering",
                "phase": "Long-term",
                "why_now": "It extends the production workflow toward scalable applications.",
                "career_connection": "Broadens AI engineering capability.",
                "job_connection": "Supports cloud and maintainable software expectations.",
                "learning_objective": "Build maintainable, version-controlled, cloud-deployed AI applications.",
                "practical_activity": "Deploy the containerized service to a cloud platform and add tests.",
                "expected_outcome": "A portfolio-ready production-style AI project.",
                "effort": "Medium to High",
                "prerequisites": "Docker, APIs, and Git fundamentals."
            }
        ],
        "immediate_roadmap": [
            "Deploy one existing ML project as an API.",
            "Document the deployment architecture."
        ],
        "short_term_roadmap": [
            "Learn Docker and basic MLOps.",
            "Add model/version tracking."
        ],
        "long_term_roadmap": [
            "Develop cloud deployment capability.",
            "Strengthen testing and software engineering practices."
        ]
    },

    "simulation": {
        "scenario": "Suppose the candidate completes an end-to-end ML deployment project.",
        "scenario_interpretation": "The scenario adds demonstrated deployment experience to the hypothetical state.",
        "current_state_summary": "The candidate has ML project experience with limited production deployment evidence.",
        "hypothetical_state_summary": "The candidate would have stronger evidence of deploying and serving an ML system.",
        "skill_gap_changes": [
            {
                "skill_or_capability": "Production ML deployment",
                "current_state": "Limited evidence",
                "hypothetical_state": "Demonstrated through a completed deployment project",
                "change_explanation": "The hypothetical project directly addresses the deployment gap."
            }
        ],
        "career_path_changes": [
            {
                "career_path": "Machine Learning Engineer",
                "change": "The path becomes more directly supported by demonstrated deployment experience."
            }
        ],
        "job_alignment_changes": [
            {
                "area": "Deployment capability",
                "change": "The candidate would have stronger evidence related to the selected job's deployment requirements."
            }
        ],
        "priority_changes": [
            "After deployment, shift attention toward MLOps and cloud practices."
        ],
        "roadmap_changes": [
            "Move production deployment from a learning objective into a completed-project state.",
            "Advance the next stage toward MLOps and cloud deployment."
        ],
        "limitations": [
            "This is hypothetical and does not modify the actual candidate profile."
        ],
        "simulation_summary": "The scenario would reduce the deployment-related development gap while leaving other development areas to be addressed."
    },

    "reevaluation": {
        "new_information": "The candidate has completed an end-to-end ML deployment project.",
        "information_interpretation": "This is new hypothetical evidence of practical deployment capability.",
        "changed_areas": [
            {
                "area": "Production deployment",
                "previous_state": "Limited evidence of production deployment.",
                "updated_view": "The candidate now has direct project evidence of deploying an ML application.",
                "reason_for_change": "The new information directly addresses the previous development gap."
            }
        ],
        "unchanged_areas": [
            "Core Python and machine learning foundation",
            "Need to strengthen broader MLOps practices",
            "Need for continued software engineering development"
        ],
        "updated_skill_gaps": [
            "Production deployment gap is reduced.",
            "MLOps and cloud practices remain development areas."
        ],
        "updated_career_considerations": [
            "Machine learning engineering remains a relevant direction."
        ],
        "updated_job_considerations": [
            "Deployment-related requirements are now supported by stronger evidence."
        ],
        "updated_priorities": [
            "Move toward MLOps and cloud practices.",
            "Strengthen testing and production monitoring."
        ],
        "roadmap_adjustments": [
            {
                "adjustment": "Advance from basic deployment to MLOps.",
                "reason": "Deployment is now represented by a completed project."
            }
        ],
        "recommended_next_action": "Add monitoring, versioning, and reproducibility to the deployed ML project.",
        "re_evaluation_summary": "The new information reduces one development gap and shifts attention toward the next production-oriented capabilities.",
        "limitations": [
            "This demo result is illustrative and would normally be generated from newly supplied evidence."
        ]
    }
}


def get_demo_data():
    """Return a fresh demo-data dictionary for UI testing."""
    import copy
    return copy.deepcopy(DEMO_DATA)
