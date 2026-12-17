from app.agents.profile_agent import profile_analysis_agent
from app.agents.skill_gap_agent import skill_gap_agent
from app.agents.career_path_agent import career_path_agent
from app.agents.job_intelligence_agent import job_intelligence_agent
from app.agents.career_job_alignment_agent import (
    career_job_alignment_agent
)
from app.agents.decision_engine import decision_engine


sample_resume = """
AATHIFA THASLEEM S

Education:
Master's degree in Artificial Intelligence and Machine Learning.

Skills:
Python, Machine Learning, Deep Learning, SQL, Streamlit.

Projects:
Smart Invoice Information Extractor using OCR.
Crop Yield Prediction using Machine Learning.
Advertising Spend and Sales Prediction.

Experience:
Academic project experience in machine learning
and artificial intelligence.

Certifications:
Machine Learning certification.

Career Goal:
Interested in Artificial Intelligence and Machine Learning careers.
"""


sample_job_description = """
Machine Learning Engineer

We are looking for a Machine Learning Engineer to
design, develop and deploy machine learning solutions.

Responsibilities:

- Develop and train machine learning models.
- Build data preprocessing and feature engineering pipelines.
- Deploy machine learning models into production.
- Work with software engineers and data scientists.
- Monitor model performance after deployment.

Required Skills:

- Strong Python programming.
- Machine learning fundamentals.
- Experience with SQL.
- Understanding of deep learning.
- Experience building machine learning applications.

Preferred Skills:

- PyTorch or TensorFlow.
- Docker and Kubernetes.
- AWS or Google Cloud.
- MLflow.
- FastAPI.

Qualifications:

- Bachelor's or Master's degree in Computer Science,
  Artificial Intelligence, Machine Learning,
  Data Science, or a related field.

Experience:

- Academic or professional experience developing
  machine learning projects.
- Experience deploying machine learning applications
  is preferred.
"""


print("\n========================================")
print("STEP 1: PROFILE ANALYSIS")
print("========================================\n")

profile_result = profile_analysis_agent.analyze(
    sample_resume
)

if profile_result["status"] != "success":

    print("❌ Profile analysis failed.")
    print(profile_result["message"])
    raise SystemExit

profile = profile_result["profile"]

print("✅ Profile analysis completed.")


print("\n========================================")
print("STEP 2: SKILL GAP ANALYSIS")
print("========================================\n")

skill_gap_result = skill_gap_agent.analyze(
    profile
)

if skill_gap_result["status"] != "success":

    print("❌ Skill gap analysis failed.")
    print(skill_gap_result["message"])
    raise SystemExit

skill_gap = skill_gap_result["skill_gap"]

print("✅ Skill gap analysis completed.")


print("\n========================================")
print("STEP 3: CAREER PATH ANALYSIS")
print("========================================\n")

career_result = career_path_agent.analyze(
    profile,
    skill_gap
)

if career_result["status"] != "success":

    print("❌ Career path analysis failed.")
    print(career_result["message"])
    raise SystemExit

career_analysis = career_result["career_analysis"]

print("✅ Career path analysis completed.")


print("\n========================================")
print("STEP 4: JOB INTELLIGENCE")
print("========================================\n")

job_result = job_intelligence_agent.analyze(
    sample_job_description
)

if job_result["status"] != "success":

    print("❌ Job intelligence analysis failed.")
    print(job_result["message"])
    raise SystemExit

job_analysis = job_result["job_analysis"]

print("✅ Job intelligence analysis completed.")


print("\n========================================")
print("STEP 5: CAREER-JOB ALIGNMENT")
print("========================================\n")

alignment_result = career_job_alignment_agent.analyze(
    profile,
    skill_gap,
    career_analysis,
    job_analysis
)

if alignment_result["status"] != "success":

    print("❌ Career-job alignment failed.")
    print(alignment_result["message"])
    raise SystemExit

alignment = alignment_result["alignment"]

print("✅ Career-job alignment completed.")


print("\n========================================")
print("STEP 6: DECISION ENGINE")
print("========================================\n")

decision_result = decision_engine.analyze(
    profile,
    skill_gap,
    career_analysis,
    job_analysis,
    alignment
)

if decision_result["status"] != "success":

    print("❌ Decision engine failed.")
    print(decision_result["message"])
    raise SystemExit

decision = decision_result["decision"]

print("✅ Decision engine completed.")


print("\n========================================")
print("PRIORITIZED DEVELOPMENT ACTIONS")
print("========================================\n")


for action in decision.get(
    "prioritized_actions",
    []
):

    print(
        f"\nPriority {action.get('priority')}"
    )

    print(
        f"Action: {action.get('action')}"
    )

    print(
        f"Reason: {action.get('reason')}"
    )

    print(
        f"Related Skill Gap: "
        f"{action.get('related_skill_gap')}"
    )

    print(
        f"Career Relevance: "
        f"{action.get('career_relevance')}"
    )

    print(
        f"Job Relevance: "
        f"{action.get('job_relevance')}"
    )

    print(
        f"Learning Effort: "
        f"{action.get('learning_effort')}"
    )

    print(
        f"Expected Benefit: "
        f"{action.get('expected_benefit')}"
    )


print("\n========================================")
print("IMMEDIATE FOCUS")
print("========================================\n")

print(
    decision.get(
        "immediate_focus"
    )
)


print("\n========================================")
print("LONG-TERM FOCUS")
print("========================================\n")

print(
    decision.get(
        "long_term_focus"
    )
)


print("\n========================================")
print("DECISION SUMMARY")
print("========================================\n")

print(
    decision.get(
        "decision_summary"
    )
)