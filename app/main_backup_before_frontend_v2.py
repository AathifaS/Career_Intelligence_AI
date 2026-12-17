import hashlib

import streamlit as st

from app.services.resume_parser import extract_resume_text
from app.agents.profile_agent import profile_analysis_agent
from app.agents.skill_gap_agent import skill_gap_agent
from app.agents.career_path_agent import career_path_agent
from app.agents.job_intelligence_agent import job_intelligence_agent
from app.agents.career_job_alignment_agent import career_job_alignment_agent
from app.agents.decision_engine import decision_engine
from app.agents.market_intelligence_agent import market_intelligence_agent
from app.agents.roadmap_agent import career_roadmap_agent
from app.agents.simulation_agent import simulation_agent
from app.agents.reevaluation_agent import reevaluation_agent
from app.demo_data import get_demo_data


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Career Intelligence AI",
    page_icon="🎯",
    layout="wide"
)


# =========================================================
# SESSION STATE INITIALIZATION
# =========================================================

DEFAULT_STATE = {
    "resume_text": None,
    "resume_hash": None,
    "profile": None,
    "skill_gap": None,
    "career_analysis": None,
    "retrieved_knowledge": [],
    "job_analysis": None,
    "job_hash": None,
    "alignment": None,
    "decision": None,
    "market_intelligence": None,
    "market_citations": [],
    "roadmap": None,
    "simulation": None,
    "reevaluation": None,
    "demo_mode": False,
    "demo_data_loaded": False,
}


for key, value in DEFAULT_STATE.items():

    if key not in st.session_state:

        st.session_state[key] = value


# =========================================================
# HELPER FUNCTION
# =========================================================

def get_file_hash(uploaded_file):
    """
    Create a unique hash for the uploaded resume.

    This helps us detect whether the user uploaded
    a new resume.
    """

    file_bytes = uploaded_file.getvalue()

    return hashlib.sha256(file_bytes).hexdigest()


def load_demo_data():
    """
    Load isolated fixture data for UI/integration testing.

    This does not call Gemini and does not replace any real
    AI agent implementation.
    """

    demo = get_demo_data()

    for key, value in demo.items():
        st.session_state[key] = value

    st.session_state.resume_hash = "DEMO_RESUME"
    st.session_state.job_hash = "DEMO_JOB"
    st.session_state.market_citations = []
    st.session_state.demo_mode = True
    st.session_state.demo_data_loaded = True


def demo_is_active():
    """Return True whenever Demo Mode is ON.

    IMPORTANT: this is the single gate used by every AI action.
    Uploading a file, extracting text, resetting analysis, or
    loading demo data must never turn Demo Mode off unless the
    user explicitly clicks Turn Off Demo Mode.
    """
    return bool(st.session_state.get("demo_mode", False))


def demo_status_text():
    """Return a clear UI label for the current execution mode."""
    if demo_is_active():
        return "🧪 DEMO MODE ON — Gemini/API calls are disabled."
    return "🤖 REAL AI MODE — Gemini/API calls are enabled."


def get_current_demo():
    """Return fresh demo fixtures without changing session state."""
    return get_demo_data()


# =========================================================
# TITLE
# =========================================================

st.title(
    "🎯 Agentic AI-Based Career Intelligence System"
)

st.write(
    "Personalized career analysis using Gemini AI, "
    "semantic retrieval, and multi-agent reasoning."
)

st.info(
    "Development mode: each AI agent runs only when "
    "you explicitly click its button. Results are stored "
    "in the current Streamlit session to avoid unnecessary "
    "Gemini API calls."
)

st.divider()

# =========================================================
# CURRENT EXECUTION MODE
# =========================================================

if demo_is_active():
    st.success(demo_status_text())
else:
    st.info(demo_status_text())

# =========================================================
# TEST / DEMO MODE
# =========================================================

with st.expander("🧪 Test Mode — Use without Gemini quota"):

    st.write(
        "This mode loads isolated sample outputs so the remaining "
        "Streamlit workflow can be tested without making Gemini API calls."
    )

    st.warning(
        "Demo data is for UI/integration testing only. "
        "It is not a replacement for the real AI agents or live market intelligence."
    )

    # -----------------------------------------------------
    # STATE 1 — DEMO MODE OFF
    # Show ONLY the button to turn Demo Mode on.
    # -----------------------------------------------------

    if not st.session_state.get("demo_mode", False):

        st.info(
            "🔴 Demo Mode is OFF. The app is using the real AI workflow."
        )

        if st.button("🟢 Turn On Demo Mode", key="turn_on_demo_mode"):
            st.session_state["demo_mode"] = True
            st.session_state["demo_data_loaded"] = False
            st.rerun()

    # -----------------------------------------------------
    # STATE 2 — DEMO MODE ON
    # Show BOTH Load Demo Data and Turn Off Demo Mode.
    # This remains the same after demo data is loaded.
    # -----------------------------------------------------

    else:

        if st.session_state.get("demo_data_loaded", False):
            st.success(
                "🟢 Demo Mode is ON and demo data is loaded."
            )
            st.info(
                "The displayed results are illustrative demo data for "
                "UI/integration testing only."
            )
        else:
            st.success(
                "🟢 Demo Mode is ON. You are now in testing mode."
            )
            st.write(
                "Demo Mode is enabled, but demo data has not been loaded yet."
            )

        demo_col1, demo_col2 = st.columns(2)

        with demo_col1:
            if st.button("🧪 Load Demo Data", key="load_demo_data"):
                load_demo_data()
                st.rerun()

        with demo_col2:
            if st.button("🔴 Turn Off Demo Mode", key="turn_off_demo_mode"):
                st.session_state["demo_mode"] = False
                st.session_state["demo_data_loaded"] = False

                # Clear illustrative/demo results.
                for key in [
                    "profile",
                    "skill_gap",
                    "career_analysis",
                    "retrieved_knowledge",
                    "job_analysis",
                    "job_hash",
                    "alignment",
                    "decision",
                    "market_intelligence",
                    "market_citations",
                    "roadmap",
                    "simulation",
                    "reevaluation",
                ]:
                    if key in DEFAULT_STATE:
                        st.session_state[key] = DEFAULT_STATE[key]

                st.rerun()


# STEP 1 — RESUME UPLOAD
# =========================================================

st.header(
    "📄 Step 1 — Upload Your Resume"
)

uploaded_file = st.file_uploader(
    "Upload your resume",
    type=["pdf", "docx", "txt"]
)


# =========================================================
# HANDLE NEW RESUME
# =========================================================

if uploaded_file is not None:

    current_hash = get_file_hash(
        uploaded_file
    )

    # -----------------------------------------------------
    # Detect a new resume
    # -----------------------------------------------------

    if (
        st.session_state.resume_hash is not None
        and
        current_hash != st.session_state.resume_hash
    ):

        # Clear previous resume-related analysis

        st.session_state.resume_text = None
        st.session_state.profile = None
        st.session_state.skill_gap = None
        st.session_state.career_analysis = None
        st.session_state.retrieved_knowledge = []
        st.session_state.alignment = None
        st.session_state.decision = None
        st.session_state.market_intelligence = None
        st.session_state.market_citations = []
        st.session_state.market_citations = []
        st.session_state.roadmap = None
        st.session_state.simulation = None
        st.session_state.reevaluation = None

    st.session_state.resume_hash = current_hash

    st.success(
        f"Resume selected: {uploaded_file.name}"
    )


    # =====================================================
    # EXTRACT RESUME BUTTON
    # =====================================================

    extract_button = st.button(
        "📖 Extract Resume Text"
    )


    if extract_button:

        with st.spinner(
            "Reading the resume..."
        ):

            resume_text = extract_resume_text(
                uploaded_file
            )

        if (
            not resume_text
            or not resume_text.strip()
        ):

            st.error(
                "Could not extract text from the resume."
            )

        elif resume_text == "Unsupported file type.":

            st.error(
                "Unsupported file type."
            )

        else:

            st.session_state.resume_text = resume_text

            # New extracted text means previous AI
            # analysis should be cleared.

            st.session_state.profile = None
            st.session_state.skill_gap = None
            st.session_state.career_analysis = None
            st.session_state.retrieved_knowledge = []
            st.session_state.alignment = None
            st.session_state.decision = None
            st.session_state.market_intelligence = None
            st.session_state.market_citations = []
            st.session_state.roadmap = None
            st.session_state.simulation = None
            st.session_state.reevaluation = None
            st.session_state.decision = None
            st.session_state.market_intelligence = None
            st.session_state.market_citations = []
            st.session_state.decision = None

            st.success(
                "Resume text extracted successfully!"
            )


# =========================================================
# DISPLAY EXTRACTED RESUME
# =========================================================

if st.session_state.resume_text is not None:

    st.divider()

    st.header(
        "📑 Extracted Resume Text"
    )

    with st.expander(
        "Click to view extracted resume text"
    ):

        st.text(
            st.session_state.resume_text
        )


# =========================================================
# STEP 2 — PROFILE ANALYSIS
# =========================================================

if st.session_state.resume_text is not None:

    st.divider()

    st.header(
        "🤖 Step 2 — Profile Analysis Agent"
    )

    if demo_is_active():
        st.write(
            "🧪 Demo Mode: Profile Analysis uses prepared demo output. "
            "Gemini will NOT be called."
        )
    else:
        st.write(
            "The Profile Analysis Agent uses Gemini to "
            "understand the candidate's education, skills, "
            "projects, experience, strengths, and career interests."
        )

    analyze_profile = st.button(
        "🤖 Analyze Profile",
        type="primary"
    )

    if analyze_profile:

        if demo_is_active():
            demo = get_current_demo()
            st.session_state.profile = demo["profile"]
            st.success("🧪 Demo profile analysis completed — Gemini was not called.")
        else:
            with st.spinner(
                "🤖 Real AI Mode: Gemini is analyzing the candidate profile..."
            ):

                profile_result = (
                    profile_analysis_agent.analyze(
                        st.session_state.resume_text
                    )
                )

            if profile_result["status"] == "success":
                st.session_state.profile = profile_result["profile"]
                st.success("Profile analysis completed!")
            else:
                st.error("Profile analysis failed.")
                st.code(profile_result.get("message", "Unknown error."))




# =========================================================
# DISPLAY PROFILE
# =========================================================

if st.session_state.profile is not None:

    profile = st.session_state.profile

    st.divider()

    st.header(
        "👤 AI Profile Analysis Result"
    )


    # -----------------------------------------------------
    # Candidate
    # -----------------------------------------------------

    st.subheader(
        "👤 Candidate"
    )

    st.write(
        profile.get(
            "candidate_name",
            "Not available"
        )
    )


    # -----------------------------------------------------
    # Education
    # -----------------------------------------------------

    st.subheader(
        "🎓 Education"
    )

    education = profile.get(
        "education",
        []
    )

    if education:

        for item in education:

            st.write(
                f"• {item}"
            )

    else:

        st.write(
            "Not mentioned in the resume."
        )


    # -----------------------------------------------------
    # Technical Skills
    # -----------------------------------------------------

    st.subheader(
        "💻 Technical Skills"
    )

    technical_skills = profile.get(
        "technical_skills",
        []
    )

    if technical_skills:

        st.write(
            " • ".join(
                str(skill)
                for skill in technical_skills
            )
        )

    else:

        st.write(
            "Not mentioned in the resume."
        )


    # -----------------------------------------------------
    # Soft Skills
    # -----------------------------------------------------

    st.subheader(
        "🤝 Soft Skills"
    )

    soft_skills = profile.get(
        "soft_skills",
        []
    )

    if soft_skills:

        for skill in soft_skills:

            st.write(
                f"• {skill}"
            )

    else:

        st.write(
            "Not mentioned in the resume."
        )


    # -----------------------------------------------------
    # Projects
    # -----------------------------------------------------

    st.subheader(
        "🛠️ Projects"
    )

    projects = profile.get(
        "projects",
        []
    )

    if projects:

        for project in projects:

            st.write(
                f"• {project}"
            )

    else:

        st.write(
            "Not mentioned in the resume."
        )


    # -----------------------------------------------------
    # Experience
    # -----------------------------------------------------

    st.subheader(
        "💼 Experience"
    )

    experience = profile.get(
        "experience",
        []
    )

    if experience:

        for item in experience:

            st.write(
                f"• {item}"
            )

    else:

        st.write(
            "Not mentioned in the resume."
        )


    # -----------------------------------------------------
    # Certifications
    # -----------------------------------------------------

    st.subheader(
        "📜 Certifications"
    )

    certifications = profile.get(
        "certifications",
        []
    )

    if certifications:

        for item in certifications:

            st.write(
                f"• {item}"
            )

    else:

        st.write(
            "Not mentioned in the resume."
        )


    # -----------------------------------------------------
    # Strengths
    # -----------------------------------------------------

    st.subheader(
        "💪 Strengths"
    )

    strengths = profile.get(
        "strengths",
        []
    )

    if strengths:

        for item in strengths:

            st.write(
                f"• {item}"
            )

    else:

        st.write(
            "Not identified."
        )


    # -----------------------------------------------------
    # Improvement Areas
    # -----------------------------------------------------

    st.subheader(
        "📈 Improvement Areas"
    )

    improvement_areas = profile.get(
        "improvement_areas",
        []
    )

    if improvement_areas:

        for item in improvement_areas:

            st.write(
                f"• {item}"
            )

    else:

        st.write(
            "Not identified."
        )


    # -----------------------------------------------------
    # Career Interests
    # -----------------------------------------------------

    st.subheader(
        "🎯 Career Interests"
    )

    career_interests = profile.get(
        "career_interests",
        []
    )

    if career_interests:

        for item in career_interests:

            st.write(
                f"• {item}"
            )

    else:

        st.write(
            "Not identified."
        )


# =========================================================
# STEP 3 — SKILL GAP ANALYSIS
# =========================================================

if st.session_state.profile is not None:

    st.divider()

    st.header(
        "🧠 Step 3 — Skill Gap Analysis Agent"
    )

    st.write(
        "This agent uses the AI-generated candidate "
        "profile to reason about current capabilities, "
        "required skill areas, and development gaps."
    )

    analyze_skill_gap = st.button(
        "🧠 Analyze Skill Gaps"
    )

    if analyze_skill_gap:

        if demo_is_active():
            demo = get_current_demo()
            st.session_state.skill_gap = demo["skill_gap"]
            st.success("🧪 Demo skill-gap analysis completed — Gemini was not called.")
        else:
            with st.spinner(
                "Gemini is analyzing the candidate's skill gaps..."
            ):

                skill_gap_result = (
                    skill_gap_agent.analyze(
                        st.session_state.profile
                    )
                )

            if skill_gap_result["status"] == "success":
                st.session_state.skill_gap = skill_gap_result["skill_gap"]
                st.success("Skill gap analysis completed!")
            else:
                st.error("Skill gap analysis failed.")
                st.code(skill_gap_result.get("message", "Unknown error."))




# =========================================================
# DISPLAY SKILL GAP ANALYSIS
# =========================================================

if st.session_state.skill_gap is not None:

    skill_gap = st.session_state.skill_gap

    st.divider()

    st.header(
        "🧠 AI Skill Gap Analysis Result"
    )


    # -----------------------------------------------------
    # Current Skills
    # -----------------------------------------------------

    st.subheader(
        "✅ Current Skills"
    )

    current_skills = skill_gap.get(
        "current_skills",
        []
    )

    if current_skills:

        for skill in current_skills:

            st.write(
                f"• {skill}"
            )

    else:

        st.write(
            "No current skills identified."
        )


    # -----------------------------------------------------
    # Required Skill Areas
    # -----------------------------------------------------

    st.subheader(
        "📚 Required Skill Areas"
    )

    required_skill_areas = skill_gap.get(
        "required_skill_areas",
        []
    )

    if required_skill_areas:

        for skill in required_skill_areas:

            st.write(
                f"• {skill}"
            )

    else:

        st.write(
            "No required skill areas identified."
        )


    # -----------------------------------------------------
    # Skill Gaps
    # -----------------------------------------------------

    st.subheader(
        "⚠️ Identified Skill Gaps"
    )

    skill_gaps = skill_gap.get(
        "skill_gaps",
        []
    )

    if skill_gaps:

        for gap in skill_gaps:

            st.markdown(
                f"### {gap.get('skill', 'Unknown skill')}"
            )

            st.write(
                f"**Importance:** "
                f"{gap.get('importance', 'Not specified')}"
            )

            st.write(
                f"**Why it matters:** "
                f"{gap.get('reason', 'Not specified')}"
            )

            st.write(
                f"**Recommended action:** "
                f"{gap.get('recommended_action', 'Not specified')}"
            )

            st.divider()

    else:

        st.write(
            "No significant skill gaps identified."
        )


    # -----------------------------------------------------
    # Strength Areas
    # -----------------------------------------------------

    st.subheader(
        "💪 Strength Areas"
    )

    strength_areas = skill_gap.get(
        "strength_areas",
        []
    )

    if strength_areas:

        for strength in strength_areas:

            st.write(
                f"• {strength}"
            )

    else:

        st.write(
            "No specific strength areas identified."
        )


    # -----------------------------------------------------
    # Overall Assessment
    # -----------------------------------------------------

    st.subheader(
        "📝 Overall Skill Assessment"
    )

    st.write(
        skill_gap.get(
            "overall_assessment",
            "No assessment available."
        )
    )


# =========================================================
# STEP 4 — CAREER PATH ANALYSIS
# =========================================================

if (
    st.session_state.profile is not None
    and
    st.session_state.skill_gap is not None
):

    st.divider()

    st.header(
        "🎯 Step 4 — Career Path Analysis Agent"
    )

    st.write(
        "This agent retrieves relevant career knowledge "
        "using semantic search and then uses Gemini to "
        "reason about possible career directions."
    )

    analyze_career = st.button(
        "🎯 Analyze Career Paths"
    )

    if analyze_career:

        if demo_is_active():
            demo = get_current_demo()
            st.session_state.career_analysis = demo["career_analysis"]
            st.session_state.retrieved_knowledge = demo["retrieved_knowledge"]
            st.success("🧪 Demo career analysis completed — Gemini was not called.")
        else:
            with st.spinner(
                "Retrieving career knowledge and "
                "analyzing career paths..."
            ):

                career_result = (
                    career_path_agent.analyze(
                        st.session_state.profile,
                        st.session_state.skill_gap
                    )
                )

            if career_result["status"] == "success":
                st.session_state.career_analysis = career_result["career_analysis"]
                st.session_state.retrieved_knowledge = career_result.get("retrieved_knowledge", [])
                st.success("Career path analysis completed!")
            else:
                st.error("Career path analysis failed.")
                st.code(career_result.get("message", "Unknown error."))


    

# =========================================================
# DISPLAY CAREER ANALYSIS
# =========================================================

if st.session_state.career_analysis is not None:

    career_analysis = (
        st.session_state.career_analysis
    )

    st.divider()

    st.header(
        "🎯 AI Career Path Analysis Result"
    )


    # -----------------------------------------------------
    # Career Directions
    # -----------------------------------------------------

    st.subheader(
        "🚀 Possible Career Directions"
    )

    career_paths = career_analysis.get(
        "career_paths",
        []
    )

    if career_paths:

        for index, career in enumerate(
            career_paths,
            start=1
        ):

            st.markdown(
                f"### {index}. "
                f"{career.get('career_title', 'Unknown career')}"
            )

            st.write(
                "**Why it fits:**"
            )

            st.write(
                career.get(
                    "fit_explanation",
                    "Not available."
                )
            )


            st.write(
                "**Supporting Skills:**"
            )

            supporting_skills = career.get(
                "supporting_skills",
                []
            )

            if supporting_skills:

                for skill in supporting_skills:

                    st.write(
                        f"• {skill}"
                    )

            else:

                st.write(
                    "Not identified."
                )


            st.write(
                "**Development Areas:**"
            )

            development_areas = career.get(
                "development_areas",
                []
            )

            if development_areas:

                for area in development_areas:

                    st.write(
                        f"• {area}"
                    )

            else:

                st.write(
                    "Not identified."
                )


            st.write(
                "**Career Outlook:**"
            )

            st.write(
                career.get(
                    "career_outlook",
                    "Not available."
                )
            )

            st.divider()

    else:

        st.write(
            "No career directions were identified."
        )


    # -----------------------------------------------------
    # Career Summary
    # -----------------------------------------------------

    st.subheader(
        "📝 Career Direction Summary"
    )

    st.write(
        career_analysis.get(
            "career_direction_summary",
            "No summary available."
        )
    )


    # -----------------------------------------------------
    # Retrieved Knowledge
    # -----------------------------------------------------

    st.subheader(
        "📚 Retrieved Career Knowledge"
    )

    retrieved_knowledge = (
        st.session_state.retrieved_knowledge
    )

    if retrieved_knowledge:

        for index, source in enumerate(
            retrieved_knowledge,
            start=1
        ):

            with st.expander(
                f"Knowledge Source {index}"
            ):

                st.write(
                    f"**Semantic Similarity:** "
                    f"{source.get('similarity', 'N/A')}"
                )

                st.text(
                    source.get(
                        "text",
                        ""
                    )
                )

    else:

        st.write(
            "No retrieved knowledge available."
        )


# =========================================================
# STEP 5 — JOB INTELLIGENCE
# =========================================================

st.divider()

st.header(
    "💼 Step 5 — Job Intelligence Agent"
)

st.write(
    "Paste a job description. The Job Intelligence "
    "Agent will understand the role using Gemini."
)


job_description = st.text_area(
    "Paste Job Description",
    height=300,
    placeholder=(
        "Paste the complete job description here..."
    ),
    key="job_description_input"
)


analyze_job = st.button(
    "🔎 Analyze Job Description"
)


if analyze_job:

    if not job_description.strip():

        st.warning(
            "Please paste a job description first."
        )

    else:

        current_job_hash = hashlib.sha256(
            job_description.encode(
                "utf-8"
            )
        ).hexdigest()


        # -------------------------------------------------
        # Check if this exact job was already analyzed
        # -------------------------------------------------

        if (
            st.session_state.job_hash
            ==
            current_job_hash
            and
            st.session_state.job_analysis is not None
        ):

            st.info(
                "This job description has already been "
                "analyzed in this session. The saved result "
                "will be reused without another Gemini call."
            )

        else:

            if demo_is_active():
                demo = get_current_demo()
                st.session_state.job_analysis = demo["job_analysis"]
                st.session_state.job_hash = current_job_hash
                st.session_state.alignment = None
                st.session_state.decision = None
                st.session_state.market_intelligence = None
                st.session_state.market_citations = []
                st.session_state.roadmap = None
                st.session_state.simulation = None
                st.session_state.reevaluation = None
                st.success("🧪 Demo job analysis completed — Gemini was not called.")
            else:
                with st.spinner(
                    "Gemini is analyzing the job description..."
                ):
                    job_result = job_intelligence_agent.analyze(
                        job_description
                    )

                if job_result["status"] == "success":
                    st.session_state.job_analysis = job_result["job_analysis"]
                    st.session_state.job_hash = current_job_hash
                    st.session_state.alignment = None
                    st.session_state.decision = None
                    st.session_state.market_intelligence = None
                    st.session_state.market_citations = []
                    st.session_state.roadmap = None
                    st.session_state.simulation = None
                    st.session_state.reevaluation = None
                    st.success("Job intelligence analysis completed!")
                else:
                    st.error("Job intelligence analysis failed.")
                    st.code(job_result.get("message", "Unknown error."))

# =========================================================
# DISPLAY JOB INTELLIGENCE
# =========================================================

if st.session_state.job_analysis is not None:

    job_analysis = (
        st.session_state.job_analysis
    )

    st.divider()

    st.header(
        "🔎 Job Intelligence Results"
    )


    # -----------------------------------------------------
    # Job Title
    # -----------------------------------------------------

    st.subheader(
        "💼 Job Title"
    )

    st.write(
        job_analysis.get(
            "job_title",
            "Not available."
        )
    )


    # -----------------------------------------------------
    # Role Summary
    # -----------------------------------------------------

    st.subheader(
        "📝 Role Summary"
    )

    st.write(
        job_analysis.get(
            "role_summary",
            "Not available."
        )
    )


    # -----------------------------------------------------
    # Required Skills
    # -----------------------------------------------------

    st.subheader(
        "🔴 Required Skills"
    )

    required_skills = job_analysis.get(
        "required_skills",
        []
    )

    if required_skills:

        for skill in required_skills:

            st.write(
                f"• {skill}"
            )

    else:

        st.write(
            "No required skills identified."
        )


    # -----------------------------------------------------
    # Preferred Skills
    # -----------------------------------------------------

    st.subheader(
        "🟡 Preferred Skills"
    )

    preferred_skills = job_analysis.get(
        "preferred_skills",
        []
    )

    if preferred_skills:

        for skill in preferred_skills:

            st.write(
                f"• {skill}"
            )

    else:

        st.write(
            "No preferred skills identified."
        )


    # -----------------------------------------------------
    # Responsibilities
    # -----------------------------------------------------

    st.subheader(
        "📋 Responsibilities"
    )

    responsibilities = job_analysis.get(
        "responsibilities",
        []
    )

    if responsibilities:

        for responsibility in responsibilities:

            st.write(
                f"• {responsibility}"
            )

    else:

        st.write(
            "No responsibilities identified."
        )


    # -----------------------------------------------------
    # Qualifications
    # -----------------------------------------------------

    st.subheader(
        "🎓 Qualifications"
    )

    qualifications = job_analysis.get(
        "qualifications",
        []
    )

    if qualifications:

        for qualification in qualifications:

            st.write(
                f"• {qualification}"
            )

    else:

        st.write(
            "No qualifications identified."
        )


    # -----------------------------------------------------
    # Experience Requirements
    # -----------------------------------------------------

    st.subheader(
        "💼 Experience Requirements"
    )

    experience_requirements = job_analysis.get(
        "experience_requirements",
        []
    )

    if experience_requirements:

        for requirement in experience_requirements:

            st.write(
                f"• {requirement}"
            )

    else:

        st.write(
            "No experience requirements identified."
        )


    # -----------------------------------------------------
    # Tools and Technologies
    # -----------------------------------------------------

    st.subheader(
        "🛠️ Tools & Technologies"
    )

    tools_and_technologies = job_analysis.get(
        "tools_and_technologies",
        []
    )

    if tools_and_technologies:

        for tool in tools_and_technologies:

            st.write(
                f"• {tool}"
            )

    else:

        st.write(
            "No tools or technologies identified."
        )


    # -----------------------------------------------------
    # Important Competencies
    # -----------------------------------------------------

    st.subheader(
        "⭐ Important Competencies"
    )

    important_competencies = job_analysis.get(
        "important_competencies",
        []
    )

    if important_competencies:

        for competency in important_competencies:

            st.write(
                f"• {competency}"
            )

    else:

        st.write(
            "No important competencies identified."
        )


# =========================================================
# STEP 6 — CAREER–JOB ALIGNMENT
# =========================================================

if (
    st.session_state.profile is not None
    and
    st.session_state.skill_gap is not None
    and
    st.session_state.career_analysis is not None
    and
    st.session_state.job_analysis is not None
):

    st.divider()

    st.header(
        "🤝 Step 6 — Career–Job Alignment Agent"
    )

    st.write(
        "This agent semantically compares the candidate's "
        "background with the selected job description using "
        "the Profile, Skill Gap, Career Path, and Job "
        "Intelligence analyses."
    )

    analyze_alignment = st.button(
        "🤝 Analyze Career–Job Alignment"
    )

    if analyze_alignment:

        if demo_is_active():
            demo = get_current_demo()
            st.session_state.alignment = demo["alignment"]
            st.success("🧪 Demo career–job alignment completed — Gemini was not called.")
        else:
            with st.spinner(
                "Gemini is analyzing the career–job alignment..."
            ):

                alignment_result = (
                    career_job_alignment_agent.analyze(
                        st.session_state.profile,
                        st.session_state.skill_gap,
                        st.session_state.career_analysis,
                        st.session_state.job_analysis
                    )
                )

            if alignment_result["status"] == "success":
                st.session_state.alignment = alignment_result["alignment"]
                st.success("Career–job alignment completed!")
            else:
                st.error("Career–job alignment failed.")
                st.code(alignment_result.get("message", "Unknown error."))




# =========================================================
# DISPLAY CAREER–JOB ALIGNMENT
# =========================================================

if st.session_state.alignment is not None:

    alignment = st.session_state.alignment

    st.divider()

    st.header(
        "🤝 Career–Job Alignment Results"
    )

    st.subheader(
        "💼 Analyzed Job"
    )

    st.write(
        alignment.get(
            "job_title",
            "Not available."
        )
    )

    st.subheader(
        "✅ Matching Capabilities"
    )

    matching_capabilities = alignment.get(
        "matching_capabilities",
        []
    )

    if matching_capabilities:

        for match in matching_capabilities:

            st.markdown(
                f"### {match.get('capability', 'Unknown capability')}"
            )

            st.write(
                f"**Candidate Evidence:** "
                f"{match.get('candidate_evidence', 'Not available.')}"
            )

            st.write(
                f"**Job Requirement:** "
                f"{match.get('job_requirement', 'Not available.')}"
            )

            st.write(
                f"**Explanation:** "
                f"{match.get('explanation', 'Not available.')}"
            )

            st.divider()

    else:

        st.write(
            "No matching capabilities identified."
        )

    st.subheader(
        "⚠️ Development Gaps for This Job"
    )

    development_gaps = alignment.get(
        "development_gaps",
        []
    )

    if development_gaps:

        for gap in development_gaps:

            st.markdown(
                f"### {gap.get('capability', 'Unknown capability')}"
            )

            st.write(
                f"**Job Requirement:** "
                f"{gap.get('job_requirement', 'Not available.')}"
            )

            st.write(
                f"**Candidate Status:** "
                f"{gap.get('candidate_status', 'Not available.')}"
            )

            st.write(
                f"**Explanation:** "
                f"{gap.get('explanation', 'Not available.')}"
            )

            st.divider()

    else:

        st.write(
            "No development gaps identified for this job."
        )

    st.subheader(
        "💪 Relevant Strengths"
    )

    relevant_strengths = alignment.get(
        "relevant_strengths",
        []
    )

    if relevant_strengths:

        for strength in relevant_strengths:

            st.write(
                f"• {strength}"
            )

    else:

        st.write(
            "No specific relevant strengths identified."
        )

    st.subheader(
        "📌 Development Priority"
    )

    development_priority = alignment.get(
        "development_priority",
        []
    )

    if development_priority:

        for index, priority in enumerate(
            development_priority,
            start=1
        ):

            st.write(
                f"{index}. {priority}"
            )

    else:

        st.write(
            "No development priorities identified."
        )

    st.subheader(
        "📝 Alignment Summary"
    )

    st.write(
        alignment.get(
            "alignment_summary",
            "No alignment summary available."
        )
    )


# =========================================================
# STEP 7 — CAREER DECISION ENGINE
# =========================================================

if (
    st.session_state.profile is not None
    and st.session_state.skill_gap is not None
    and st.session_state.career_analysis is not None
    and st.session_state.job_analysis is not None
    and st.session_state.alignment is not None
):

    st.divider()

    st.header("🧠 Step 7 — Career Decision Engine")

    st.write(
        "The Decision Engine reasons over the candidate profile, "
        "skill gaps, career directions, job requirements, and "
        "career–job alignment to prioritize development actions."
    )

    analyze_decision = st.button(
        "🧠 Generate Career Decision",
        type="primary"
    )

    if analyze_decision:

        if demo_is_active():
            demo = get_current_demo()
            st.session_state.decision = demo["decision"]
            st.success("🧪 Demo career decision generated — Gemini was not called.")
        else:
            with st.spinner("Gemini is generating the personalized career decision..."):
                decision_result = decision_engine.analyze(
                    st.session_state.profile,
                    st.session_state.skill_gap,
                    st.session_state.career_analysis,
                    st.session_state.job_analysis,
                    st.session_state.alignment
                )

            if decision_result["status"] == "success":
                st.session_state.decision = decision_result["decision"]
                st.success("Career decision generated successfully!")
            else:
                st.error("Career decision generation failed.")
                st.code(decision_result.get("message", "Unknown error."))


# =========================================================
# DISPLAY CAREER DECISION
# =========================================================

if st.session_state.decision is not None:

    decision = st.session_state.decision

    st.divider()
    st.header("🧠 Career Decision Results")

    st.subheader("📝 Decision Summary")
    st.write(
        decision.get(
            "decision_summary",
            "No decision summary available."
        )
    )

    st.subheader("📌 Prioritized Development Actions")

    prioritized_actions = decision.get("prioritized_actions", [])

    if prioritized_actions:
        for action in prioritized_actions:
            st.markdown(
                f"### Priority {action.get('priority', 'N/A')}: "
                f"{action.get('action', 'No action specified')}"
            )
            st.write(f"**Why it matters:** {action.get('reason', 'Not available.')}")
            st.write(f"**Related skill gap:** {action.get('related_skill_gap', 'Not specified.')}")
            st.write(f"**Career relevance:** {action.get('career_relevance', 'Not specified.')}")
            st.write(f"**Job relevance:** {action.get('job_relevance', 'Not specified.')}")
            st.write(f"**Learning effort:** {action.get('learning_effort', 'Not specified.')}")
            st.write(f"**Expected benefit:** {action.get('expected_benefit', 'Not specified.')}")
            st.divider()
    else:
        st.write("No prioritized development actions were identified.")

    st.subheader("🎯 Immediate Focus")
    st.write(decision.get("immediate_focus", "No immediate focus available."))

    st.subheader("🚀 Long-Term Focus")
    st.write(decision.get("long_term_focus", "No long-term focus available."))


# =========================================================
# STEP 8 — MARKET INTELLIGENCE
# =========================================================

if (
    st.session_state.profile is not None
    and
    st.session_state.skill_gap is not None
    and
    st.session_state.career_analysis is not None
    and
    st.session_state.job_analysis is not None
    and
    st.session_state.alignment is not None
):

    st.divider()

    st.header(
        "🌐 Step 8 — Market Intelligence Agent"
    )

    st.write(
        "This agent uses Gemini with Google Search grounding "
        "to examine current market information relevant to "
        "the selected career direction and job."
    )

    st.info(
        "Market information is grounded in current web sources. "
        "The system does not create salary figures, employment "
        "probabilities, or market scores without evidence."
    )

    analyze_market = st.button(
        "🌐 Analyze Market Intelligence"
    )

    if analyze_market:

        if demo_is_active():
            demo = get_current_demo()
            st.session_state.market_intelligence = demo["market_intelligence"]
            st.session_state.market_citations = []
            st.success("🧪 Demo market intelligence loaded — Gemini and live search were not called.")
        else:
            with st.spinner(
                "Searching current market information and analyzing evidence..."
            ):

                market_result = market_intelligence_agent.analyze(
                    st.session_state.profile,
                    st.session_state.skill_gap,
                    st.session_state.career_analysis,
                    st.session_state.job_analysis
                )

            if market_result["status"] == "success":
                st.session_state.market_intelligence = market_result["market_intelligence"]
                st.session_state.market_citations = market_result.get("citations", [])
            else:
                st.error("Market intelligence analysis failed.")
                st.code(market_result.get("message", "Unknown error."))



# =========================================================
# DISPLAY MARKET INTELLIGENCE
# =========================================================

if st.session_state.market_intelligence is not None:

    market = st.session_state.market_intelligence

    st.divider()

    st.header(
        "🌐 Market Intelligence Results"
    )

    st.subheader("🎯 Target Role")
    st.write(
        market.get(
            "target_role",
            "Not available."
        )
    )

    st.subheader("📊 Market Overview")
    st.write(
        market.get(
            "market_overview",
            "Not available."
        )
    )

    st.subheader("🔥 In-Demand Skill Areas")
    in_demand = market.get(
        "in_demand_skill_areas",
        []
    )

    if in_demand:
        for item in in_demand:
            st.write(f"• {item}")
    else:
        st.write("No supported skill areas identified.")

    st.subheader("🛠️ Relevant Technologies")
    technologies = market.get(
        "relevant_technologies",
        []
    )

    if technologies:
        for item in technologies:
            st.write(f"• {item}")
    else:
        st.write("No supported technologies identified.")

    st.subheader("📈 Industry Trends")
    trends = market.get(
        "industry_trends",
        []
    )

    if trends:
        for item in trends:
            st.write(f"• {item}")
    else:
        st.write("No current trends identified.")

    st.subheader("👤 Candidate Relevance")
    candidate_relevance = market.get(
        "candidate_relevance",
        []
    )

    if candidate_relevance:
        for item in candidate_relevance:
            st.markdown(
                f"### {item.get('area', 'Unknown area')}"
            )
            st.write(
                f"**Evidence:** "
                f"{item.get('evidence', 'Not available.')}"
            )
            st.write(
                f"**Relevance:** "
                f"{item.get('relevance', 'Not available.')}"
            )
            st.divider()
    else:
        st.write("No candidate-specific relevance identified.")

    st.subheader("⚠️ Market Considerations")
    considerations = market.get(
        "market_considerations",
        []
    )

    if considerations:
        for item in considerations:
            st.write(f"• {item}")
    else:
        st.write("No additional considerations identified.")

    st.subheader("📝 Evidence Summary")
    st.write(
        market.get(
            "evidence_summary",
            "No evidence summary available."
        )
    )

    st.subheader("🔗 Web Sources")
    citations = st.session_state.market_citations

    if citations:
        for source in citations:
            title = source.get("title", source.get("url", "Source"))
            url = source.get("url", "")
            if url:
                st.markdown(f"- [{title}]({url})")
    else:
        st.write(
            "No citation links were returned by the search-grounded response."
        )


# =========================================================
# STEP 9 — AI CAREER ROADMAP
# =========================================================

if (
    st.session_state.profile is not None
    and st.session_state.skill_gap is not None
    and st.session_state.career_analysis is not None
    and st.session_state.job_analysis is not None
    and st.session_state.alignment is not None
    and st.session_state.decision is not None
    and st.session_state.market_intelligence is not None
):

    st.divider()

    st.header(
        "🗺️ Step 9 — AI Career Roadmap Agent"
    )

    st.write(
        "This agent synthesizes the previous analyses to create "
        "a personalized development roadmap. The broader career "
        "direction remains distinct from the selected job target."
    )

    st.info(
        "The roadmap is generated from the candidate evidence, "
        "decision priorities, job requirements, and current market "
        "context. It does not guarantee employment outcomes."
    )

    generate_roadmap = st.button(
        "🗺️ Generate Career Roadmap",
        type="primary"
    )

    if generate_roadmap:

        if demo_is_active():
            demo = get_current_demo()
            st.session_state.roadmap = demo["roadmap"]
            st.success("🧪 Demo career roadmap loaded — Gemini was not called.")
        else:
            with st.spinner(
                "Gemini is creating the personalized career roadmap..."
            ):

                roadmap_result = career_roadmap_agent.generate(
                    st.session_state.profile,
                    st.session_state.skill_gap,
                    st.session_state.career_analysis,
                    st.session_state.job_analysis,
                    st.session_state.alignment,
                    st.session_state.decision,
                    st.session_state.market_intelligence
                )

            if roadmap_result["status"] == "success":
                st.session_state.roadmap = roadmap_result["roadmap"]
                st.success("Career roadmap generated successfully!")
            else:
                st.error("Career roadmap generation failed.")
                st.code(roadmap_result.get("message", "Unknown error."))



# =========================================================
# DISPLAY AI CAREER ROADMAP
# =========================================================

if st.session_state.roadmap is not None:

    roadmap = st.session_state.roadmap

    st.divider()

    st.header(
        "🗺️ AI Career Roadmap Results"
    )

    st.subheader("🎯 Career Goal Context")
    st.write(
        roadmap.get(
            "career_goal_context",
            "Not available."
        )
    )

    st.subheader("💼 Selected Job Context")
    st.write(
        roadmap.get(
            "selected_job_context",
            "Not available."
        )
    )

    st.subheader("📝 Roadmap Summary")
    st.write(
        roadmap.get(
            "roadmap_summary",
            "No roadmap summary available."
        )
    )

    st.subheader("🛣️ Roadmap Steps")

    roadmap_steps = roadmap.get(
        "roadmap_steps",
        []
    )

    if roadmap_steps:

        for item in roadmap_steps:

            st.markdown(
                f"### Step {item.get('step', 'N/A')}: "
                f"{item.get('skill_or_capability', 'Not specified')}"
            )

            st.write(
                f"**Phase:** {item.get('phase', 'Not specified')}"
            )

            st.write(
                f"**Why now:** {item.get('why_now', 'Not available.')}"
            )

            st.write(
                f"**Career connection:** "
                f"{item.get('career_connection', 'Not available.')}"
            )

            st.write(
                f"**Job connection:** "
                f"{item.get('job_connection', 'Not available.')}"
            )

            st.write(
                f"**Learning objective:** "
                f"{item.get('learning_objective', 'Not available.')}"
            )

            st.write(
                f"**Practical activity:** "
                f"{item.get('practical_activity', 'Not available.')}"
            )

            st.write(
                f"**Expected outcome:** "
                f"{item.get('expected_outcome', 'Not available.')}"
            )

            st.write(
                f"**Learning effort:** "
                f"{item.get('learning_effort', 'Not specified')}"
            )

            prerequisites = item.get(
                "prerequisites",
                []
            )

            st.write("**Prerequisites:**")

            # A prerequisite may arrive as either a single
            # string or a list of strings. Do not iterate over
            # a string character-by-character.
            if isinstance(prerequisites, str):
                prerequisites = [prerequisites]

            if prerequisites:
                for prerequisite in prerequisites:
                    st.write(f"• {prerequisite}")
            else:
                st.write("None identified.")

            st.divider()

    else:
        st.write(
            "No roadmap steps were generated."
        )

    st.subheader("⚡ Immediate Roadmap")
    immediate_roadmap = roadmap.get(
        "immediate_roadmap",
        []
    )

    if immediate_roadmap:
        for item in immediate_roadmap:
            st.write(f"• {item}")
    else:
        st.write("No immediate roadmap items identified.")

    st.subheader("📅 Short-Term Roadmap")
    short_term_roadmap = roadmap.get(
        "short_term_roadmap",
        []
    )

    if short_term_roadmap:
        for item in short_term_roadmap:
            st.write(f"• {item}")
    else:
        st.write("No short-term roadmap items identified.")

    st.subheader("🚀 Long-Term Roadmap")
    long_term_roadmap = roadmap.get(
        "long_term_roadmap",
        []
    )

    if long_term_roadmap:
        for item in long_term_roadmap:
            st.write(f"• {item}")
    else:
        st.write("No long-term roadmap items identified.")

    st.subheader("⚠️ Roadmap Limitations")
    roadmap_limitations = roadmap.get(
        "roadmap_limitations",
        []
    )

    if roadmap_limitations:
        for item in roadmap_limitations:
            st.write(f"• {item}")
    else:
        st.write("No additional limitations identified.")


# =========================================================
# STEP 10 — WHAT-IF / CAREER SIMULATION
# =========================================================

if (
    st.session_state.profile is not None
    and st.session_state.skill_gap is not None
    and st.session_state.career_analysis is not None
    and st.session_state.job_analysis is not None
    and st.session_state.alignment is not None
    and st.session_state.decision is not None
    and st.session_state.market_intelligence is not None
    and st.session_state.roadmap is not None
):
    st.divider()
    st.header("🧪 Step 10 — What-If / Career Simulation Agent")
    st.write("Test a hypothetical career-development scenario without changing the candidate's actual profile or saved analysis.")
    scenario = st.text_area("What-if scenario", height=150, placeholder="Example: What if I learn Docker and AWS and build one end-to-end deployed machine learning project?", key="simulation_scenario_input")
    run_simulation = st.button("🧪 Run What-If Simulation")
    if run_simulation:
        if not scenario.strip():
            st.warning("Please enter a what-if scenario first.")
        elif demo_is_active():
            demo = get_current_demo()
            simulation = demo["simulation"]
            simulation["scenario"] = scenario
            st.session_state.simulation = simulation
            st.success("🧪 Demo what-if simulation completed — Gemini was not called.")
        else:
            with st.spinner("Gemini is simulating the hypothetical scenario..."):
                simulation_result = simulation_agent.analyze(
                    scenario, st.session_state.profile, st.session_state.skill_gap,
                    st.session_state.career_analysis, st.session_state.job_analysis,
                    st.session_state.alignment, st.session_state.decision,
                    st.session_state.market_intelligence, st.session_state.roadmap,
                )
            if simulation_result["status"] == "success":
                st.session_state.simulation = simulation_result["simulation"]
                st.success("What-if simulation completed!")
            else:
                st.error("What-if simulation failed.")
                st.code(simulation_result.get("message", "Unknown error."))


# =========================================================
# DISPLAY WHAT-IF SIMULATION
# =========================================================

if st.session_state.simulation is not None:
    simulation = st.session_state.simulation
    st.divider()
    st.header("🧪 What-If Simulation Results")
    st.subheader("💭 Scenario")
    st.write(simulation.get("scenario", "Not available."))
    st.subheader("🔎 Scenario Interpretation")
    st.write(simulation.get("scenario_interpretation", "Not available."))
    st.subheader("📍 Current State")
    st.write(simulation.get("current_state_summary", "Not available."))
    st.subheader("🔮 Hypothetical State")
    st.write(simulation.get("hypothetical_state_summary", "Not available."))

    st.subheader("📊 Skill-Gap Changes")
    skill_gap_changes = simulation.get("skill_gap_changes", [])
    if skill_gap_changes:
        for change in skill_gap_changes:
            st.markdown(f"### {change.get('skill_or_capability', 'Unknown capability')}")
            st.write(f"**Current State:** {change.get('current_state', 'Not available.')}")
            st.write(f"**Hypothetical State:** {change.get('hypothetical_state', 'Not available.')}")
            st.write(f"**Change:** {change.get('change_explanation', 'Not available.')}")
            st.divider()
    else:
        st.write("No specific skill-gap changes identified.")

    st.subheader("🎯 Career Impact")
    for item in simulation.get("career_impact", []) or ["No specific career impact identified."]:
        st.write(f"• {item}")
    st.subheader("💼 Selected Job Impact")
    for item in simulation.get("job_impact", []) or ["No specific job impact identified."]:
        st.write(f"• {item}")
    st.subheader("🗺️ Roadmap Changes")
    roadmap_changes = simulation.get("roadmap_changes", [])
    if roadmap_changes:
        for item in roadmap_changes:
            # Demo data may represent roadmap changes either as
            # structured dictionaries or as simple explanatory strings.
            if isinstance(item, dict):
                st.markdown(
                    f"**Change:** {item.get('change', 'Not available.')}"
                )
                st.write(
                    f"**Reason:** {item.get('reason', 'Not available.')}"
                )
            else:
                st.markdown(f"**Change:** {item}")
            st.divider()
    else:
        st.write("No roadmap changes identified.")
    st.subheader("📌 New Priorities")
    for index, item in enumerate(simulation.get("new_priorities", []) or ["No new priorities identified."], start=1):
        st.write(f"{index}. {item}")
    st.subheader("⚖️ Tradeoffs and Limitations")
    for item in simulation.get("tradeoffs_or_limitations", []) or ["No specific tradeoffs or limitations identified."]:
        st.write(f"• {item}")
    st.subheader("📝 Simulation Summary")
    st.write(simulation.get("simulation_summary", "No simulation summary available."))

# =========================================================
# STEP 11 — RE-EVALUATION AGENT
# =========================================================

if (
    st.session_state.profile is not None
    and st.session_state.skill_gap is not None
    and st.session_state.career_analysis is not None
    and st.session_state.job_analysis is not None
    and st.session_state.alignment is not None
    and st.session_state.decision is not None
    and st.session_state.market_intelligence is not None
    and st.session_state.roadmap is not None
):
    st.divider()
    st.header("🔄 Step 11 — Re-evaluation Agent")
    st.write(
        "Provide new candidate information or progress evidence. "
        "The agent compares it with the current analysis and explains "
        "what should be reconsidered. It does not automatically modify "
        "the stored candidate profile."
    )

    new_information = st.text_area(
        "New information for re-evaluation",
        height=180,
        placeholder=(
            "Example: I completed a Docker project and deployed a "
            "machine-learning API."
        ),
        key="reevaluation_input",
    )

    run_reevaluation = st.button("🔄 Run Re-evaluation")

    if run_reevaluation:
        if not new_information.strip():
            st.warning("Please enter new information first.")
        elif demo_is_active():
            demo = get_current_demo()
            reevaluation = demo["reevaluation"]
            reevaluation["new_information"] = new_information
            st.session_state.reevaluation = reevaluation
            st.success("🧪 Demo re-evaluation completed — Gemini was not called.")
        else:
            with st.spinner("Gemini is re-evaluating the career analysis..."):
                reevaluation_result = reevaluation_agent.analyze(
                    new_information,
                    st.session_state.profile,
                    st.session_state.skill_gap,
                    st.session_state.career_analysis,
                    st.session_state.job_analysis,
                    st.session_state.alignment,
                    st.session_state.decision,
                    st.session_state.market_intelligence,
                    st.session_state.roadmap,
                )

            if reevaluation_result["status"] == "success":
                st.session_state.reevaluation = reevaluation_result["reevaluation"]
                st.success("Re-evaluation completed!")
            else:
                st.error("Re-evaluation failed.")
                st.code(reevaluation_result.get("message", "Unknown error."))


# =========================================================
# DISPLAY RE-EVALUATION
# =========================================================

if st.session_state.reevaluation is not None:
    reevaluation = st.session_state.reevaluation

    st.divider()
    st.header("🔄 Re-evaluation Results")

    st.subheader("🆕 New Information")
    st.write(reevaluation.get("new_information", "Not available."))

    st.subheader("🔎 Information Interpretation")
    st.write(reevaluation.get("information_interpretation", "Not available."))

    st.subheader("🔁 Changed Areas")
    changed_areas = reevaluation.get("changed_areas", [])
    if changed_areas:
        for item in changed_areas:
            st.markdown(f"### {item.get('area', 'Unknown area')}")
            st.write(f"**Previous State:** {item.get('previous_state', 'Not available.')}")
            st.write(f"**Updated View:** {item.get('updated_view', 'Not available.')}")
            st.write(f"**Why It Changed:** {item.get('reason_for_change', 'Not available.')}")
            st.divider()
    else:
        st.write("No significant changes identified.")

    st.subheader("➖ Unchanged Areas")
    unchanged_areas = reevaluation.get("unchanged_areas", [])
    if unchanged_areas:
        for item in unchanged_areas:
            st.write(f"• {item}")
    else:
        st.write("No unchanged areas were identified.")

    st.subheader("⚠️ Updated Skill-Gap Considerations")
    for item in reevaluation.get("updated_skill_gaps", []) or ["No updated skill-gap considerations identified."]:
        st.write(f"• {item}")

    st.subheader("🎯 Updated Career Considerations")
    for item in reevaluation.get("updated_career_considerations", []) or ["No updated career considerations identified."]:
        st.write(f"• {item}")

    st.subheader("💼 Updated Job Considerations")
    for item in reevaluation.get("updated_job_considerations", []) or ["No updated job considerations identified."]:
        st.write(f"• {item}")

    st.subheader("📌 Updated Priorities")
    for index, item in enumerate(
        reevaluation.get("updated_priorities", []) or ["No updated priorities identified."],
        start=1,
    ):
        st.write(f"{index}. {item}")

    st.subheader("🗺️ Roadmap Adjustments")
    roadmap_adjustments = reevaluation.get("roadmap_adjustments", [])
    if roadmap_adjustments:
        for item in roadmap_adjustments:
            st.markdown(f"**Adjustment:** {item.get('adjustment', 'Not available.')}")
            st.write(f"**Reason:** {item.get('reason', 'Not available.')}")
            st.divider()
    else:
        st.write("No roadmap adjustments identified.")

    st.subheader("➡️ Recommended Next Action")
    st.write(reevaluation.get("recommended_next_action", "Not available."))

    st.subheader("📝 Re-evaluation Summary")
    st.write(reevaluation.get("re_evaluation_summary", "No summary available."))

    st.subheader("⚠️ Limitations")
    for item in reevaluation.get("limitations", []) or ["No specific limitations identified."]:
        st.write(f"• {item}")

# =========================================================
# DEVELOPMENT STATUS
# =========================================================

st.divider()
st.header("📊 Development Status")

status_items = [
    ("Profile", st.session_state.profile),
    ("Skill Gap", st.session_state.skill_gap),
    ("Career Path", st.session_state.career_analysis),
    ("Job Intelligence", st.session_state.job_analysis),
    ("Alignment", st.session_state.alignment),
    ("Decision", st.session_state.decision),
    ("Market", st.session_state.market_intelligence),
    ("Roadmap", st.session_state.roadmap),
    ("Simulation", st.session_state.simulation),
    ("Re-evaluation", st.session_state.reevaluation),
]

for row_start in range(0, len(status_items), 5):
    cols = st.columns(5)
    for col, (label, value) in zip(cols, status_items[row_start:row_start + 5]):
        with col:
            if value is not None:
                st.success(f"{label} ✅")
            else:
                st.info(f"{label} ⏳")


# =========================================================
# RESET BUTTON
# =========================================================

st.divider()

if st.button(
    "🔄 Reset Current Analysis"
):

    # Preserve the current testing mode so a reset does not
    # accidentally switch the application back to live Gemini.
    current_demo_mode = st.session_state.get(
        "demo_mode",
        False
    )

    for key, value in DEFAULT_STATE.items():

        st.session_state[key] = value

    st.session_state.demo_mode = current_demo_mode

    st.rerun()


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "Powered by Gemini | Agentic AI-Based Autonomous "
    "Career Intelligence and Decision Support System"
)
