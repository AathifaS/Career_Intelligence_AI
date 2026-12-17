from app.agents.profile_agent import profile_analysis_agent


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
Academic project experience in machine learning and artificial intelligence.

Certifications:
Machine Learning certification.

Career Goal:
Interested in Artificial Intelligence and Machine Learning careers.
"""


result = profile_analysis_agent.analyze(sample_resume)


if result["status"] == "success":
    print("\n========== PROFILE ANALYSIS ==========\n")
    print(result["analysis"])
else:
    print("\n❌ Profile analysis failed.")
    print(result["message"])