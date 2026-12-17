from app.agents.profile_agent import profile_analysis_agent
from app.agents.skill_gap_agent import skill_gap_agent
from app.agents.career_path_agent import career_path_agent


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


print("\n========================================")
print("STEP 1: PROFILE ANALYSIS")
print("========================================\n")


profile_result = profile_analysis_agent.analyze(sample_resume)


if profile_result["status"] != "success":

    print("❌ Profile analysis failed.")
    print(profile_result["message"])

else:

    profile = profile_result["profile"]

    print("✅ Profile analysis completed.")

    print("\nCandidate:")
    print(profile.get("candidate_name"))

    print("\nTechnical Skills:")
    print(profile.get("technical_skills"))

    print("\nCareer Interests:")
    print(profile.get("career_interests"))


    print("\n========================================")
    print("STEP 2: SKILL GAP ANALYSIS")
    print("========================================\n")


    skill_gap_result = skill_gap_agent.analyze(profile)


    if skill_gap_result["status"] != "success":

        print("❌ Skill gap analysis failed.")
        print(skill_gap_result["message"])

    else:

        skill_gap = skill_gap_result["skill_gap"]

        print("✅ Skill gap analysis completed.")

        print("\nSkill Gaps:")

        for gap in skill_gap.get("skill_gaps", []):

            print(
                f"- {gap.get('skill')} "
                f"({gap.get('importance')})"
            )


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

        else:

            print("✅ Career path analysis completed.\n")

            career_analysis = career_result["career_analysis"]


            print("CAREER PATHS")
            print("-------------------------")

            for career in career_analysis.get(
                "career_paths",
                []
            ):

                print(
                    f"\nCareer: "
                    f"{career.get('career_title')}"
                )

                print(
                    f"\nWhy it fits:\n"
                    f"{career.get('fit_explanation')}"
                )

                print("\nSupporting skills:")

                for skill in career.get(
                    "supporting_skills",
                    []
                ):
                    print(f"- {skill}")


                print("\nDevelopment areas:")

                for area in career.get(
                    "development_areas",
                    []
                ):
                    print(f"- {area}")


                print("\nCareer outlook:")

                print(
                    career.get(
                        "career_outlook"
                    )
                )


            print(
                "\n========================================"
            )

            print(
                "CAREER DIRECTION SUMMARY"
            )

            print(
                "========================================\n"
            )

            print(
                career_analysis.get(
                    "career_direction_summary"
                )
            )