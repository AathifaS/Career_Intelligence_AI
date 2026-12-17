from app.agents.career_path_agent import career_path_agent


print("\n========================================")
print("RAG-ENHANCED CAREER PATH TEST")
print("========================================\n")


profile = {
    "candidate_name": "AATHIFA THASLEEM S",
    "education": [
        "MSc Artificial Intelligence and Machine Learning"
    ],
    "technical_skills": [
        "Python",
        "Machine Learning",
        "Deep Learning",
        "SQL",
        "Streamlit",
        "OCR"
    ],
    "soft_skills": [
        "Problem solving",
        "Communication"
    ],
    "projects": [
        "Smart Invoice Information Extractor",
        "Machine Learning based applications"
    ],
    "experience": [],
    "certifications": [],
    "strengths": [
        "Machine learning knowledge",
        "Deep learning knowledge",
        "AI application development"
    ],
    "improvement_areas": [
        "Deployment",
        "MLOps",
        "Software engineering practices"
    ],
    "career_interests": [
        "AI/ML careers"
    ]
}


skill_gap = {
    "current_skills": [
        "Python",
        "Machine Learning",
        "Deep Learning",
        "SQL"
    ],
    "required_skill_areas": [
        "Model deployment",
        "MLOps",
        "Software engineering"
    ],
    "skill_gaps": [
        {
            "skill": "MLOps",
            "importance": "High",
            "reason": "Useful for moving machine learning systems toward production.",
            "recommended_action": "Learn model deployment and monitoring practices."
        },
        {
            "skill": "Cloud deployment",
            "importance": "Medium",
            "reason": "Can support deployment of machine learning applications.",
            "recommended_action": "Develop practical cloud deployment knowledge."
        }
    ],
    "strength_areas": [
        "Machine Learning",
        "Deep Learning",
        "Python"
    ],
    "overall_assessment": (
        "The candidate has a foundation in AI and machine learning "
        "with development areas in deployment and production practices."
    )
}


print("Running RAG-enhanced Career Path Agent...")


result = career_path_agent.analyze(
    profile,
    skill_gap
)


if result["status"] == "success":

    career_analysis = result["career_analysis"]

    print("\n========================================")
    print("CAREER PATHS")
    print("========================================\n")

    for index, career in enumerate(
        career_analysis["career_paths"],
        start=1
    ):

        print(
            f"{index}. {career['career_title']}"
        )

        print(
            "\nWhy it fits:"
        )

        print(
            career["fit_explanation"]
        )

        print(
            "\nSupporting skills:"
        )

        for skill in career["supporting_skills"]:
            print(
                f"- {skill}"
            )

        print(
            "\nDevelopment areas:"
        )

        for area in career["development_areas"]:
            print(
                f"- {area}"
            )

        print(
            "\nCareer outlook:"
        )

        print(
            career["career_outlook"]
        )

        print(
            "\n----------------------------------------"
        )


    print(
        "\nCareer Direction Summary:"
    )

    print(
        career_analysis[
            "career_direction_summary"
        ]
    )


    print(
        "\n========================================"
    )

    print(
        "RETRIEVED RAG KNOWLEDGE"
    )

    print(
        "========================================\n"
    )


    for index, item in enumerate(
        result["retrieved_knowledge"],
        start=1
    ):

        print(
            f"Source {index}"
        )

        print(
            "Similarity:",
            round(
                item["similarity"],
                4
            )
        )

        print(
            "Section:",
            item["text"].split("\n")[0]
        )

        print(
            "\n----------------------------------------"
        )


else:

    print(
        "\n❌ Career Path Agent failed."
    )

    print(
        "Error:",
        result["message"]
    )