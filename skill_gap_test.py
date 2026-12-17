from app.agents.profile_agent import profile_analysis_agent
from app.agents.skill_gap_agent import skill_gap_agent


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

        print("✅ Skill gap analysis completed.\n")

        skill_gap = skill_gap_result["skill_gap"]

        print("CURRENT SKILLS")
        print("-------------------------")

        for skill in skill_gap.get("current_skills", []):
            print(f"- {skill}")


        print("\nREQUIRED SKILL AREAS")
        print("-------------------------")

        for skill in skill_gap.get("required_skill_areas", []):
            print(f"- {skill}")


        print("\nSKILL GAPS")
        print("-------------------------")

        for gap in skill_gap.get("skill_gaps", []):

            print(f"\nSkill: {gap.get('skill')}")
            print(f"Importance: {gap.get('importance')}")
            print(f"Reason: {gap.get('reason')}")
            print(
                f"Recommended Action: "
                f"{gap.get('recommended_action')}"
            )


        print("\nSTRENGTH AREAS")
        print("-------------------------")

        for strength in skill_gap.get("strength_areas", []):
            print(f"- {strength}")


        print("\nOVERALL ASSESSMENT")
        print("-------------------------")

        print(skill_gap.get("overall_assessment"))