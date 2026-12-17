from app.agents.job_intelligence_agent import job_intelligence_agent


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
print("JOB INTELLIGENCE AGENT")
print("========================================\n")


result = job_intelligence_agent.analyze(
    sample_job_description
)


if result["status"] != "success":

    print("❌ Job analysis failed.")
    print(result["message"])

else:

    print("✅ Job analysis completed.\n")

    job = result["job_analysis"]


    print("JOB TITLE")
    print("-------------------------")
    print(job.get("job_title"))


    print("\nROLE SUMMARY")
    print("-------------------------")
    print(job.get("role_summary"))


    print("\nREQUIRED SKILLS")
    print("-------------------------")

    for skill in job.get("required_skills", []):
        print(f"- {skill}")


    print("\nPREFERRED SKILLS")
    print("-------------------------")

    for skill in job.get("preferred_skills", []):
        print(f"- {skill}")


    print("\nRESPONSIBILITIES")
    print("-------------------------")

    for item in job.get("responsibilities", []):
        print(f"- {item}")


    print("\nQUALIFICATIONS")
    print("-------------------------")

    for item in job.get("qualifications", []):
        print(f"- {item}")


    print("\nEXPERIENCE REQUIREMENTS")
    print("-------------------------")

    for item in job.get("experience_requirements", []):
        print(f"- {item}")


    print("\nTOOLS AND TECHNOLOGIES")
    print("-------------------------")

    for item in job.get("tools_and_technologies", []):
        print(f"- {item}")


    print("\nIMPORTANT COMPETENCIES")
    print("-------------------------")

    for item in job.get("important_competencies", []):
        print(f"- {item}")