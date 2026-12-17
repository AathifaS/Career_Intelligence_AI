import hashlib
import copy
import streamlit as st

from app.services.resume_parser import extract_resume_text
from app.agents.profile_agent import profile_analysis_agent
from app.agents.career_path_agent import career_path_agent
from app.agents.job_intelligence_agent import job_intelligence_agent
from app.agents.job_skill_gap_agent import job_skill_gap_agent
from app.agents.career_job_alignment_agent import career_job_alignment_agent
from app.agents.market_intelligence_agent import market_intelligence_agent
from app.agents.decision_engine import decision_engine
from app.agents.roadmap_agent import career_roadmap_agent
from app.agents.simulation_agent import simulation_agent
from app.agents.reevaluation_agent import reevaluation_agent
from app.demo_data import get_demo_data


# ============================================================
# PAGE
# ============================================================

st.set_page_config(
    page_title="Career Intelligence AI",
    page_icon="🎯",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container {max-width: 1380px; padding-top: 2rem; padding-bottom: 3rem;}
    [data-testid="stAppViewContainer"] {background:#f7f8fb;}
    .hero {
        background:#111827; color:white; border-radius:22px;
        padding:30px 34px; margin-bottom:18px;
    }
    .hero-title {font-size:2.15rem; font-weight:800;}
    .hero-sub {opacity:.72; margin-top:6px;}
    .mode-card {
        background:white; border:1px solid #e5e7eb;
        border-radius:16px; padding:18px 20px; margin:14px 0;
    }
    .stage-card {
        background:white; border:1px solid #e5e7eb;
        border-radius:14px; padding:15px; min-height:95px;
    }
    .stage-number {font-size:.72rem; color:#6b7280; font-weight:700;}
    .stage-name {font-size:1rem; font-weight:750; margin-top:6px;}
    .result-card {
        background:white; border:1px solid #e5e7eb;
        border-radius:16px; padding:18px 20px; margin:12px 0;
    }
    .stButton > button {border-radius:10px; min-height:42px; font-weight:600;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# SESSION STATE
# ============================================================

DEFAULT_STATE = {
    "mode": "Workflow",
    "current_stage": 1,
    "resume_text": None,
    "resume_hash": None,
    "profile": None,
    "career_analysis": None,
    "retrieved_knowledge": [],
    "job_analysis": None,
    "job_hash": None,
    "skill_gap": None,
    "alignment": None,
    "market_intelligence": None,
    "market_citations": [],
    "decision": None,
    "roadmap": None,
    "simulation": None,
    "reevaluation": None,
    "demo_mode": False,
    "demo_data_loaded": False,
    "individual_result": None,
    "individual_agent": None,
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = copy.deepcopy(value)


# ============================================================
# COMMON HELPERS
# ============================================================

STAGES = [
    (1, "Profile / Resume", "📄", "resume_text"),
    (2, "Profile Intelligence", "🧠", "profile"),
    (3, "Career Paths", "🧭", "career_analysis"),
    (4, "Target Job", "💼", "job_analysis"),
    (5, "Skill Gap & Alignment", "🎯", "skill_gap"),
    (6, "Market Intelligence", "🌐", "market_intelligence"),
    (7, "Decision Engine", "⚡", "decision"),
    (8, "Career Roadmap", "🗺️", "roadmap"),
    (9, "What-If Simulation", "🔮", "simulation"),
    (10, "Re-evaluation", "🔄", "reevaluation"),
]


def demo_is_active():
    return bool(st.session_state.get("demo_mode", False))


def demo_data():
    return get_demo_data()


def reset_analysis():
    keep_mode = st.session_state.get("demo_mode", False)
    st.session_state.current_stage = 1
    for key, value in DEFAULT_STATE.items():
        st.session_state[key] = copy.deepcopy(value)
    st.session_state.demo_mode = keep_mode


def file_hash(uploaded_file):
    return hashlib.sha256(uploaded_file.getvalue()).hexdigest()


def run_live(callable_fn, error_text="AI analysis failed."):
    try:
        return callable_fn()
    except Exception as exc:
        return {"status": "error", "message": str(exc), "error_text": error_text}


def show_result(result):
    """Generic renderer for structured JSON returned by an agent."""
    if result is None:
        return

    if isinstance(result, dict):
        for key, value in result.items():
            label = key.replace("_", " ").title()
            if isinstance(value, list):
                st.subheader(label)
                if not value:
                    st.write("No information returned.")
                else:
                    for item in value:
                        if isinstance(item, dict):
                            with st.container(border=True):
                                for sub_key, sub_value in item.items():
                                    sub_label = sub_key.replace("_", " ").title()
                                    st.write(f"**{sub_label}:**")
                                    if isinstance(sub_value, list):
                                        for x in sub_value:
                                            st.write(f"• {x}")
                                    else:
                                        st.write(sub_value)
                        else:
                            st.write(f"• {item}")
            elif isinstance(value, dict):
                st.subheader(label)
                show_result(value)
            else:
                st.write(f"**{label}:** {value}")
    else:
        st.write(result)


def show_status():
    st.subheader("System Status")
    items = [
        ("1. Profile / Resume", st.session_state.resume_text),
        ("2. Profile Intelligence", st.session_state.profile),
        ("3. Career Paths", st.session_state.career_analysis),
        ("4. Target Job", st.session_state.job_analysis),
        (
            "5. Skill Gap & Alignment",
            st.session_state.skill_gap if (
                st.session_state.skill_gap is not None
                and st.session_state.alignment is not None
            ) else None,
        ),
        ("6. Market Intelligence", st.session_state.market_intelligence),
        ("7. Decision Engine", st.session_state.decision),
        ("8. Career Roadmap", st.session_state.roadmap),
        ("9. What-If Simulation", st.session_state.simulation),
        ("10. Re-evaluation", st.session_state.reevaluation),
    ]

    cols = st.columns(5)
    for i, (label, value) in enumerate(items):
        with cols[i % 5]:
            if value is not None:
                st.success(f"{label} ✅")
            else:
                st.info(f"{label} ⏳")


# ============================================================
# DEMO CONTROL
# ============================================================

with st.sidebar:
    st.markdown("### 🎯 Career Intelligence AI")
    st.caption("Agentic AI-Based Autonomous Career Intelligence")

    st.markdown("#### Execution Mode")

    if demo_is_active():
        st.success("🧪 DEMO MODE · Gemini OFF")
        if st.button("Turn Off Demo Mode", use_container_width=True):
            st.session_state.demo_mode = False
            st.session_state.demo_data_loaded = False
            st.rerun()
    else:
        st.info("🤖 LIVE MODE · Gemini ON")
        if st.button("Turn On Demo Mode", use_container_width=True):
            st.session_state.demo_mode = True
            st.session_state.demo_data_loaded = False
            st.rerun()

    st.divider()

    selected_mode = st.radio(
        "Choose analysis mode",
        ["Workflow", "Individual Agent Analysis"],
        index=0 if st.session_state.mode == "Workflow" else 1,
    )

    if selected_mode != st.session_state.mode:
        st.session_state.mode = selected_mode
        st.session_state.individual_result = None
        st.rerun()

    st.divider()

    if st.button("🔄 Reset Analysis", use_container_width=True):
        reset_analysis()
        st.rerun()


# ============================================================
# HEADER
# ============================================================

st.markdown(
    """
    <div class="hero">
        <div class="hero-title">Career Intelligence AI</div>
        <div class="hero-sub">
            Agentic AI-Based Autonomous Career Intelligence and Decision Support System
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if st.session_state.mode == "Workflow":
    st.info(
        "🔗 Workflow Mode: complete the 10-stage autonomous career-intelligence journey."
    )
else:
    st.info(
        "🧩 Individual Agent Mode: run one selected agent without following the full 10-stage screen."
    )


# ============================================================
# SHARED INPUT: RESUME
# ============================================================

def resume_input(label="Upload Resume"):
    uploaded = st.file_uploader(
        label,
        type=["pdf", "docx", "txt"],
        key=f"resume_upload_{st.session_state.mode}",
    )

    if uploaded is not None:
        current_hash = file_hash(uploaded)

        if st.session_state.resume_hash != current_hash:
            st.session_state.resume_hash = current_hash

        if st.button("📖 Extract Resume Text", key=f"extract_{st.session_state.mode}"):
            with st.spinner("Reading the resume..."):
                text = extract_resume_text(uploaded)

            if text and text.strip() and text != "Unsupported file type.":
                st.session_state.resume_text = text
                st.success("Resume text extracted successfully.")
            else:
                st.error("Could not extract usable resume text.")

    if st.session_state.resume_text:
        with st.expander("View extracted resume text"):
            st.text(st.session_state.resume_text)

    return st.session_state.resume_text


# ============================================================
# AI CONTEXT HELPERS
# ============================================================

def ensure_profile(resume_text):
    if st.session_state.profile is not None:
        return True

    if demo_is_active():
        st.session_state.profile = demo_data()["profile"]
        return True

    result = run_live(
        lambda: profile_analysis_agent.analyze(resume_text),
        "Profile analysis failed.",
    )

    if result.get("status") == "success":
        st.session_state.profile = result["profile"]
        return True

    st.error(result.get("message", "Profile analysis failed."))
    return False


def ensure_career():
    if st.session_state.career_analysis is not None:
        return True

    if not st.session_state.profile:
        return False

    if demo_is_active():
        demo = demo_data()
        st.session_state.career_analysis = demo["career_analysis"]
        st.session_state.retrieved_knowledge = demo.get("retrieved_knowledge", [])
        return True

    context = {
        "current_skills": st.session_state.profile.get("technical_skills", []),
        "skill_gaps": [],
        "required_skill_areas": [],
        "strength_areas": st.session_state.profile.get("strengths", []),
    }

    result = run_live(
        lambda: career_path_agent.analyze(
            st.session_state.profile,
            context,
        ),
        "Career path analysis failed.",
    )

    if result.get("status") == "success":
        st.session_state.career_analysis = result["career_analysis"]
        st.session_state.retrieved_knowledge = result.get(
            "retrieved_knowledge", []
        )
        return True

    st.error(result.get("message", "Career path analysis failed."))
    return False


def ensure_job(job_description):
    if st.session_state.job_analysis is not None:
        return True

    if demo_is_active():
        st.session_state.job_analysis = demo_data()["job_analysis"]
        return True

    result = run_live(
        lambda: job_intelligence_agent.analyze(job_description),
        "Job analysis failed.",
    )

    if result.get("status") == "success":
        st.session_state.job_analysis = result["job_analysis"]
        return True

    st.error(result.get("message", "Job analysis failed."))
    return False


def ensure_skill_gap():
    if st.session_state.skill_gap is not None:
        return True

    if not all([
        st.session_state.profile,
        st.session_state.career_analysis,
        st.session_state.job_analysis,
    ]):
        return False

    if demo_is_active():
        st.session_state.skill_gap = demo_data()["skill_gap"]
        return True

    result = run_live(
        lambda: job_skill_gap_agent.analyze(
            st.session_state.profile,
            st.session_state.career_analysis,
            st.session_state.job_analysis,
        ),
        "Skill-gap analysis failed.",
    )

    if result.get("status") == "success":
        st.session_state.skill_gap = result["skill_gap"]
        return True

    st.error(result.get("message", "Skill-gap analysis failed."))
    return False


def ensure_alignment():
    if st.session_state.alignment is not None:
        return True

    if not ensure_skill_gap():
        return False

    if demo_is_active():
        st.session_state.alignment = demo_data()["alignment"]
        return True

    result = run_live(
        lambda: career_job_alignment_agent.analyze(
            st.session_state.profile,
            st.session_state.skill_gap,
            st.session_state.career_analysis,
            st.session_state.job_analysis,
        ),
        "Career-job alignment failed.",
    )

    if result.get("status") == "success":
        st.session_state.alignment = result["alignment"]
        return True

    st.error(result.get("message", "Career-job alignment failed."))
    return False


# ============================================================
# WORKFLOW MODE
# ============================================================

def render_workflow():
    stage = st.session_state.current_stage
    number, name, icon, state_key = STAGES[stage - 1]

    st.markdown(
        f"""
        <div class="mode-card">
            <div style="font-size:.75rem;color:#6b7280;font-weight:700;">
                STAGE {stage} / 10
            </div>
            <div style="font-size:1.5rem;font-weight:800;margin-top:5px;">
                {icon} {name}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Progress
    st.progress(stage / 10)

    # Sidebar journey
    with st.sidebar:
        st.markdown("#### Workflow Journey")
        for n, stage_name, stage_icon, _ in STAGES:
            if st.button(
                f"{'●' if n == stage else '✓' if n < stage else '○'} {stage_name}",
                key=f"workflow_nav_{n}",
                use_container_width=True,
                disabled=n > stage,
            ):
                st.session_state.current_stage = n
                st.rerun()

    if stage == 1:
        workflow_stage_1()
    elif stage == 2:
        workflow_stage_2()
    elif stage == 3:
        workflow_stage_3()
    elif stage == 4:
        workflow_stage_4()
    elif stage == 5:
        workflow_stage_5()
    elif stage == 6:
        workflow_stage_6()
    elif stage == 7:
        workflow_stage_7()
    elif stage == 8:
        workflow_stage_8()
    elif stage == 9:
        workflow_stage_9()
    elif stage == 10:
        workflow_stage_10()


def workflow_stage_1():
    st.header("📄 Step 1 — Profile / Resume")
    resume_input("Upload your resume")

    if st.button("Continue →", type="primary", key="wf1_continue"):
        if st.session_state.resume_text:
            st.session_state.current_stage = 2
            st.rerun()
        else:
            st.warning("Extract your resume before continuing.")


def workflow_stage_2():
    st.header("🧠 Step 2 — Profile Intelligence")

    if not st.session_state.resume_text:
        st.warning("Complete Step 1 first.")
        return

    st.write(
        "Gemini analyzes education, skills, projects, experience, strengths, "
        "improvement areas, and career interests."
    )

    if st.button("🤖 Analyze Profile", type="primary", key="wf2_analyze"):
        if demo_is_active():
            st.session_state.profile = demo_data()["profile"]
            st.success("Demo profile loaded. Gemini was not called.")
        else:
            with st.spinner("Gemini is analyzing the profile..."):
                ensure_profile(st.session_state.resume_text)

    if st.session_state.profile:
        show_result(st.session_state.profile)

    a, b = st.columns(2)
    with a:
        if st.button("← Back", key="wf2_back"):
            st.session_state.current_stage = 1
            st.rerun()
    with b:
        if st.button("Continue →", type="primary", key="wf2_continue"):
            if st.session_state.profile:
                st.session_state.current_stage = 3
                st.rerun()
            else:
                st.warning("Analyze the profile before continuing.")


def workflow_stage_3():
    st.header("🧭 Step 3 — Career Path Intelligence")

    if not st.session_state.profile:
        st.warning("Complete Profile Intelligence first.")
        return

    st.write(
        "The Career Path Agent uses retrieved career knowledge as context "
        "and Gemini as the reasoning layer."
    )

    if st.button("🧭 Analyze Career Paths", type="primary", key="wf3_analyze"):
        if demo_is_active():
            demo = demo_data()
            st.session_state.career_analysis = demo["career_analysis"]
            st.session_state.retrieved_knowledge = demo.get(
                "retrieved_knowledge", []
            )
            st.success("Demo career analysis loaded. Gemini was not called.")
        else:
            with st.spinner("Retrieving knowledge and analyzing career paths..."):
                ensure_career()

    if st.session_state.career_analysis:
        show_result(st.session_state.career_analysis)

        if st.session_state.retrieved_knowledge:
            with st.expander("Retrieved RAG knowledge"):
                for item in st.session_state.retrieved_knowledge:
                    st.write(item)

    a, b = st.columns(2)
    with a:
        if st.button("← Back", key="wf3_back"):
            st.session_state.current_stage = 2
            st.rerun()
    with b:
        if st.button("Continue →", type="primary", key="wf3_continue"):
            if st.session_state.career_analysis:
                st.session_state.current_stage = 4
                st.rerun()
            else:
                st.warning("Analyze career paths before continuing.")


def workflow_stage_4():
    st.header("💼 Step 4 — Target Job / Job Description")

    job_description = st.text_area(
        "Paste the target job description",
        height=300,
        key="workflow_job_description",
    )

    if st.button("🔎 Analyze Job Description", type="primary", key="wf4_analyze"):
        if not job_description.strip():
            st.warning("Paste a job description first.")
        elif demo_is_active():
            st.session_state.job_analysis = demo_data()["job_analysis"]
            st.success("Demo job analysis loaded. Gemini was not called.")
        else:
            with st.spinner("Gemini is analyzing the job description..."):
                ensure_job(job_description)

    if st.session_state.job_analysis:
        show_result(st.session_state.job_analysis)

    a, b = st.columns(2)
    with a:
        if st.button("← Back", key="wf4_back"):
            st.session_state.current_stage = 3
            st.rerun()
    with b:
        if st.button("Continue →", type="primary", key="wf4_continue"):
            if st.session_state.job_analysis:
                st.session_state.current_stage = 5
                st.rerun()
            else:
                st.warning("Analyze the target job before continuing.")


def workflow_stage_5():
    st.header("🎯 Step 5 — Skill Gap & Career–Job Alignment")

    required = [
        st.session_state.profile,
        st.session_state.career_analysis,
        st.session_state.job_analysis,
    ]

    if not all(required):
        st.warning("Complete Profile, Career Paths, and Target Job first.")
        return

    if st.button(
        "🎯 Analyze Skill Gap & Alignment",
        type="primary",
        key="wf5_analyze",
    ):
        if demo_is_active():
            demo = demo_data()
            st.session_state.skill_gap = demo["skill_gap"]
            st.session_state.alignment = demo["alignment"]
            st.success("Demo skill gap and alignment loaded. Gemini was not called.")
        else:
            with st.spinner("Gemini is analyzing the job-specific skill gap..."):
                if ensure_skill_gap():
                    with st.spinner("Gemini is analyzing career-job alignment..."):
                        ensure_alignment()

    if st.session_state.skill_gap:
        st.subheader("Skill Gap")
        show_result(st.session_state.skill_gap)

    if st.session_state.alignment:
        st.subheader("Career–Job Alignment")
        show_result(st.session_state.alignment)

    a, b = st.columns(2)
    with a:
        if st.button("← Back", key="wf5_back"):
            st.session_state.current_stage = 4
            st.rerun()
    with b:
        if st.button("Continue →", type="primary", key="wf5_continue"):
            if st.session_state.skill_gap and st.session_state.alignment:
                st.session_state.current_stage = 6
                st.rerun()
            else:
                st.warning("Complete Skill Gap & Alignment before continuing.")


def workflow_stage_6():
    st.header("🌐 Step 6 — Market Intelligence")

    if not all([
        st.session_state.profile,
        st.session_state.career_analysis,
        st.session_state.job_analysis,
        st.session_state.skill_gap,
    ]):
        st.warning("Complete the earlier analysis stages first.")
        return

    st.write(
        "Market Intelligence examines current market evidence relevant to "
        "the selected career and job. In live mode, the agent may use its "
        "configured search grounding."
    )

    if st.button(
        "🌐 Analyze Market Intelligence",
        type="primary",
        key="wf6_analyze",
    ):
        if demo_is_active():
            st.session_state.market_intelligence = demo_data()[
                "market_intelligence"
            ]
            st.session_state.market_citations = []
            st.success("Demo market intelligence loaded. Gemini was not called.")
        else:
            with st.spinner("Analyzing market intelligence..."):
                result = run_live(
                    lambda: market_intelligence_agent.analyze(
                        st.session_state.profile,
                        st.session_state.skill_gap,
                        st.session_state.career_analysis,
                        st.session_state.job_analysis,
                    )
                )
                if result.get("status") == "success":
                    st.session_state.market_intelligence = result[
                        "market_intelligence"
                    ]
                    st.session_state.market_citations = result.get(
                        "citations", []
                    )
                    st.success("Market intelligence completed.")
                else:
                    st.error(result.get("message", "Market intelligence failed."))

    if st.session_state.market_intelligence:
        show_result(st.session_state.market_intelligence)

    a, b = st.columns(2)
    with a:
        if st.button("← Back", key="wf6_back"):
            st.session_state.current_stage = 5
            st.rerun()
    with b:
        if st.button("Continue →", type="primary", key="wf6_continue"):
            if st.session_state.market_intelligence:
                st.session_state.current_stage = 7
                st.rerun()
            else:
                st.warning("Analyze Market Intelligence before continuing.")


def workflow_stage_7():
    st.header("⚡ Step 7 — Career Decision Engine")

    if not all([
        st.session_state.profile,
        st.session_state.skill_gap,
        st.session_state.career_analysis,
        st.session_state.job_analysis,
        st.session_state.alignment,
    ]):
        st.warning("Complete the profile, career, job, skill-gap, and alignment stages first.")
        return

    if st.button(
        "⚡ Generate Career Decision",
        type="primary",
        key="wf7_analyze",
    ):
        if demo_is_active():
            st.session_state.decision = demo_data()["decision"]
            st.success("Demo decision loaded. Gemini was not called.")
        else:
            with st.spinner("Gemini is reasoning over the career evidence..."):
                result = run_live(
                    lambda: decision_engine.analyze(
                        st.session_state.profile,
                        st.session_state.skill_gap,
                        st.session_state.career_analysis,
                        st.session_state.job_analysis,
                        st.session_state.alignment,
                    )
                )
                if result.get("status") == "success":
                    st.session_state.decision = result["decision"]
                    st.success("Career decision generated.")
                else:
                    st.error(result.get("message", "Decision engine failed."))

    if st.session_state.decision:
        show_result(st.session_state.decision)

    a, b = st.columns(2)
    with a:
        if st.button("← Back", key="wf7_back"):
            st.session_state.current_stage = 6
            st.rerun()
    with b:
        if st.button("Continue →", type="primary", key="wf7_continue"):
            if st.session_state.decision:
                st.session_state.current_stage = 8
                st.rerun()
            else:
                st.warning("Generate the Career Decision before continuing.")


def workflow_stage_8():
    st.header("🗺️ Step 8 — Career Roadmap")

    if not all([
        st.session_state.profile,
        st.session_state.skill_gap,
        st.session_state.career_analysis,
        st.session_state.job_analysis,
        st.session_state.alignment,
        st.session_state.decision,
        st.session_state.market_intelligence,
    ]):
        st.warning("Complete the earlier intelligence and decision stages first.")
        return

    if st.button(
        "🗺️ Generate Career Roadmap",
        type="primary",
        key="wf8_analyze",
    ):
        if demo_is_active():
            st.session_state.roadmap = demo_data()["roadmap"]
            st.success("Demo roadmap loaded. Gemini was not called.")
        else:
            with st.spinner("Gemini is creating the personalized roadmap..."):
                result = run_live(
                    lambda: career_roadmap_agent.generate(
                        st.session_state.profile,
                        st.session_state.skill_gap,
                        st.session_state.career_analysis,
                        st.session_state.job_analysis,
                        st.session_state.alignment,
                        st.session_state.decision,
                        st.session_state.market_intelligence,
                    )
                )
                if result.get("status") == "success":
                    st.session_state.roadmap = result["roadmap"]
                    st.success("Career roadmap generated.")
                else:
                    st.error(result.get("message", "Roadmap generation failed."))

    if st.session_state.roadmap:
        show_result(st.session_state.roadmap)

    a, b = st.columns(2)
    with a:
        if st.button("← Back", key="wf8_back"):
            st.session_state.current_stage = 7
            st.rerun()
    with b:
        if st.button("Continue →", type="primary", key="wf8_continue"):
            if st.session_state.roadmap:
                st.session_state.current_stage = 9
                st.rerun()
            else:
                st.warning("Generate the Career Roadmap before continuing.")


def workflow_stage_9():
    st.header("🔮 Step 9 — What-If Simulation")

    if not all([
        st.session_state.profile,
        st.session_state.skill_gap,
        st.session_state.career_analysis,
        st.session_state.job_analysis,
        st.session_state.alignment,
        st.session_state.decision,
        st.session_state.market_intelligence,
        st.session_state.roadmap,
    ]):
        st.warning("Complete the earlier stages first.")
        return

    scenario = st.text_area(
        "Describe a hypothetical scenario",
        height=150,
        placeholder="Example: What if I learn Docker and AWS and deploy one ML project?",
        key="workflow_simulation",
    )

    if st.button("🔮 Run What-If Simulation", type="primary", key="wf9_analyze"):
        if not scenario.strip():
            st.warning("Enter a scenario first.")
        elif demo_is_active():
            result = copy.deepcopy(demo_data()["simulation"])
            result["scenario"] = scenario
            st.session_state.simulation = result
            st.success("Demo simulation loaded. Gemini was not called.")
        else:
            with st.spinner("Gemini is simulating the scenario..."):
                result = run_live(
                    lambda: simulation_agent.analyze(
                        scenario,
                        st.session_state.profile,
                        st.session_state.skill_gap,
                        st.session_state.career_analysis,
                        st.session_state.job_analysis,
                        st.session_state.alignment,
                        st.session_state.decision,
                        st.session_state.market_intelligence,
                        st.session_state.roadmap,
                    )
                )
                if result.get("status") == "success":
                    st.session_state.simulation = result["simulation"]
                    st.success("What-if simulation completed.")
                else:
                    st.error(result.get("message", "Simulation failed."))

    if st.session_state.simulation:
        show_result(st.session_state.simulation)

    a, b = st.columns(2)
    with a:
        if st.button("← Back", key="wf9_back"):
            st.session_state.current_stage = 8
            st.rerun()
    with b:
        if st.button("Continue →", type="primary", key="wf9_continue"):
            if st.session_state.simulation:
                st.session_state.current_stage = 10
                st.rerun()
            else:
                st.warning("Run the What-If Simulation before continuing.")


def workflow_stage_10():
    st.header("🔄 Step 10 — Re-evaluation")

    if not all([
        st.session_state.profile,
        st.session_state.skill_gap,
        st.session_state.career_analysis,
        st.session_state.job_analysis,
        st.session_state.alignment,
        st.session_state.decision,
        st.session_state.market_intelligence,
        st.session_state.roadmap,
    ]):
        st.warning("Complete the earlier stages first.")
        return

    new_information = st.text_area(
        "Enter new information or progress evidence",
        height=170,
        placeholder="Example: I completed a Docker project and deployed an ML API.",
        key="workflow_reevaluation",
    )

    if st.button("🔄 Run Re-evaluation", type="primary", key="wf10_analyze"):
        if not new_information.strip():
            st.warning("Enter new information first.")
        elif demo_is_active():
            result = copy.deepcopy(demo_data()["reevaluation"])
            result["new_information"] = new_information
            st.session_state.reevaluation = result
            st.success("Demo re-evaluation loaded. Gemini was not called.")
        else:
            with st.spinner("Gemini is re-evaluating the career analysis..."):
                result = run_live(
                    lambda: reevaluation_agent.analyze(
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
                )
                if result.get("status") == "success":
                    st.session_state.reevaluation = result["reevaluation"]
                    st.success("Re-evaluation completed.")
                else:
                    st.error(result.get("message", "Re-evaluation failed."))

    if st.session_state.reevaluation:
        show_result(st.session_state.reevaluation)

    if st.button("← Back", key="wf10_back"):
        st.session_state.current_stage = 9
        st.rerun()

    st.success("✅ Complete workflow finished.")


# ============================================================
# INDIVIDUAL AGENT MODE
# ============================================================

INDIVIDUAL_AGENTS = {
    "Profile Intelligence Agent": "profile",
    "Career Path Agent": "career",
    "Job Intelligence Agent": "job",
    "Skill Gap Agent": "skill_gap",
    "Career–Job Alignment Agent": "alignment",
    "Market Intelligence Agent": "market",
    "Career Decision Engine": "decision",
    "Career Roadmap Agent": "roadmap",
    "What-If Simulation Agent": "simulation",
    "Re-evaluation Agent": "reevaluation",
}


def render_individual():
    st.header("🧩 Individual Agent Analysis")

    st.write(
        "Choose one agent. The application will collect only the context "
        "that agent needs. Required upstream context may be prepared "
        "internally, but the screen focuses on the selected agent."
    )

    agent_name = st.selectbox(
        "Select an agent",
        list(INDIVIDUAL_AGENTS.keys()),
        key="individual_agent_select",
    )

    agent_key = INDIVIDUAL_AGENTS[agent_name]
    st.session_state.individual_agent = agent_key

    st.divider()

    # --------------------------------------------------------
    # Profile
    # --------------------------------------------------------
    if agent_key == "profile":
        st.subheader("📄 Input")
        resume = resume_input("Upload resume for Profile Intelligence")

        if st.button("🤖 Run Profile Intelligence", type="primary", key="ind_profile"):
            if not resume:
                st.warning("Upload and extract a resume first.")
            elif demo_is_active():
                st.session_state.individual_result = demo_data()["profile"]
                st.success("Demo profile loaded.")
            else:
                with st.spinner("Gemini is analyzing the profile..."):
                    result = run_live(
                        lambda: profile_analysis_agent.analyze(resume)
                    )
                if result.get("status") == "success":
                    st.session_state.individual_result = result["profile"]
                    st.session_state.profile = result["profile"]
                    st.success("Profile Intelligence completed.")
                else:
                    st.error(result.get("message", "Profile analysis failed."))

    # --------------------------------------------------------
    # Career Path
    # --------------------------------------------------------
    elif agent_key == "career":
        st.subheader("📄 Input")
        resume = resume_input("Upload resume for Career Path Analysis")

        if st.button("🧭 Run Career Path Agent", type="primary", key="ind_career"):
            if not resume:
                st.warning("Upload and extract a resume first.")
            else:
                with st.spinner("Preparing profile context..."):
                    if ensure_profile(resume):
                        if demo_is_active():
                            st.session_state.individual_result = demo_data()["career_analysis"]
                            st.session_state.career_analysis = demo_data()["career_analysis"]
                            st.success("Demo career path analysis loaded.")
                        elif ensure_career():
                            st.session_state.individual_result = st.session_state.career_analysis
                            st.success("Career Path Agent completed.")

    # --------------------------------------------------------
    # Job
    # --------------------------------------------------------
    elif agent_key == "job":
        job_description = st.text_area(
            "Paste the target job description",
            height=300,
            key="individual_job_description",
        )

        if st.button("🔎 Run Job Intelligence Agent", type="primary", key="ind_job"):
            if not job_description.strip():
                st.warning("Paste a job description first.")
            elif demo_is_active():
                st.session_state.individual_result = demo_data()["job_analysis"]
                st.session_state.job_analysis = demo_data()["job_analysis"]
                st.success("Demo job analysis loaded.")
            else:
                with st.spinner("Gemini is analyzing the job description..."):
                    result = run_live(
                        lambda: job_intelligence_agent.analyze(job_description)
                    )
                if result.get("status") == "success":
                    st.session_state.individual_result = result["job_analysis"]
                    st.session_state.job_analysis = result["job_analysis"]
                    st.success("Job Intelligence completed.")
                else:
                    st.error(result.get("message", "Job analysis failed."))

    # --------------------------------------------------------
    # Skill Gap
    # --------------------------------------------------------
    elif agent_key == "skill_gap":
        st.subheader("Required inputs")
        resume = resume_input("Upload resume for Skill Gap Analysis")
        job_description = st.text_area(
            "Paste target job description",
            height=260,
            key="individual_gap_job",
        )

        if st.button("🎯 Run Skill Gap Agent", type="primary", key="ind_gap"):
            if not resume or not job_description.strip():
                st.warning("Resume and job description are both required.")
            else:
                with st.spinner("Preparing the required AI context..."):
                    if ensure_profile(resume) and ensure_career():
                        if ensure_job(job_description):
                            if demo_is_active():
                                st.session_state.individual_result = demo_data()["skill_gap"]
                                st.session_state.skill_gap = demo_data()["skill_gap"]
                                st.success("Demo skill gap loaded.")
                            elif ensure_skill_gap():
                                st.session_state.individual_result = st.session_state.skill_gap
                                st.success("Skill Gap Agent completed.")

    # --------------------------------------------------------
    # Alignment
    # --------------------------------------------------------
    elif agent_key == "alignment":
        resume = resume_input("Upload resume for Career–Job Alignment")
        job_description = st.text_area(
            "Paste target job description",
            height=260,
            key="individual_alignment_job",
        )

        if st.button("🤝 Run Career–Job Alignment Agent", type="primary", key="ind_alignment"):
            if not resume or not job_description.strip():
                st.warning("Resume and job description are both required.")
            else:
                with st.spinner("Preparing profile, career, job, and skill-gap context..."):
                    if (
                        ensure_profile(resume)
                        and ensure_career()
                        and ensure_job(job_description)
                        and ensure_skill_gap()
                    ):
                        if demo_is_active():
                            st.session_state.individual_result = demo_data()["alignment"]
                            st.session_state.alignment = demo_data()["alignment"]
                            st.success("Demo alignment loaded.")
                        elif ensure_alignment():
                            st.session_state.individual_result = st.session_state.alignment
                            st.success("Career–Job Alignment completed.")

    # --------------------------------------------------------
    # Market
    # --------------------------------------------------------
    elif agent_key == "market":
        st.write(
            "Market Intelligence needs candidate, career, job, and skill-gap context."
        )
        if st.button("🌐 Run Market Intelligence Agent", type="primary", key="ind_market"):
            if not all([
                st.session_state.profile,
                st.session_state.career_analysis,
                st.session_state.job_analysis,
                st.session_state.skill_gap,
            ]):
                st.warning(
                    "Prepare the workflow context first, or use the Workflow mode to build it."
                )
            elif demo_is_active():
                st.session_state.individual_result = demo_data()["market_intelligence"]
                st.session_state.market_intelligence = demo_data()["market_intelligence"]
                st.success("Demo market intelligence loaded.")
            else:
                with st.spinner("Analyzing market intelligence..."):
                    result = run_live(
                        lambda: market_intelligence_agent.analyze(
                            st.session_state.profile,
                            st.session_state.skill_gap,
                            st.session_state.career_analysis,
                            st.session_state.job_analysis,
                        )
                    )
                if result.get("status") == "success":
                    st.session_state.individual_result = result["market_intelligence"]
                    st.session_state.market_intelligence = result["market_intelligence"]
                    st.session_state.market_citations = result.get("citations", [])
                    st.success("Market Intelligence completed.")
                else:
                    st.error(result.get("message", "Market intelligence failed."))

    # --------------------------------------------------------
    # Decision
    # --------------------------------------------------------
    elif agent_key == "decision":
        st.write(
            "The Decision Engine reasons over profile, skill gap, career path, "
            "target job, and alignment."
        )
        if st.button("⚡ Run Career Decision Engine", type="primary", key="ind_decision"):
            if not all([
                st.session_state.profile,
                st.session_state.skill_gap,
                st.session_state.career_analysis,
                st.session_state.job_analysis,
                st.session_state.alignment,
            ]):
                st.warning(
                    "Prepare the required workflow context first."
                )
            elif demo_is_active():
                st.session_state.individual_result = demo_data()["decision"]
                st.session_state.decision = demo_data()["decision"]
                st.success("Demo decision loaded.")
            else:
                with st.spinner("Gemini is generating the career decision..."):
                    result = run_live(
                        lambda: decision_engine.analyze(
                            st.session_state.profile,
                            st.session_state.skill_gap,
                            st.session_state.career_analysis,
                            st.session_state.job_analysis,
                            st.session_state.alignment,
                        )
                    )
                if result.get("status") == "success":
                    st.session_state.individual_result = result["decision"]
                    st.session_state.decision = result["decision"]
                    st.success("Decision Engine completed.")
                else:
                    st.error(result.get("message", "Decision engine failed."))

    # --------------------------------------------------------
    # Roadmap
    # --------------------------------------------------------
    elif agent_key == "roadmap":
        st.write(
            "The roadmap follows the broader career goal while using the selected job "
            "as supporting context. The selected job does not automatically replace the career direction."
        )
        if st.button("🗺️ Run Career Roadmap Agent", type="primary", key="ind_roadmap"):
            if not all([
                st.session_state.profile,
                st.session_state.skill_gap,
                st.session_state.career_analysis,
                st.session_state.job_analysis,
                st.session_state.alignment,
                st.session_state.decision,
                st.session_state.market_intelligence,
            ]):
                st.warning("Prepare the required workflow context first.")
            elif demo_is_active():
                st.session_state.individual_result = demo_data()["roadmap"]
                st.session_state.roadmap = demo_data()["roadmap"]
                st.success("Demo roadmap loaded.")
            else:
                with st.spinner("Gemini is generating the roadmap..."):
                    result = run_live(
                        lambda: career_roadmap_agent.generate(
                            st.session_state.profile,
                            st.session_state.skill_gap,
                            st.session_state.career_analysis,
                            st.session_state.job_analysis,
                            st.session_state.alignment,
                            st.session_state.decision,
                            st.session_state.market_intelligence,
                        )
                    )
                if result.get("status") == "success":
                    st.session_state.individual_result = result["roadmap"]
                    st.session_state.roadmap = result["roadmap"]
                    st.success("Career Roadmap Agent completed.")
                else:
                    st.error(result.get("message", "Roadmap generation failed."))

    # --------------------------------------------------------
    # Simulation
    # --------------------------------------------------------
    elif agent_key == "simulation":
        scenario = st.text_area(
            "What-if scenario",
            height=160,
            placeholder="Example: What if I learn Docker and AWS?",
            key="individual_simulation_scenario",
        )

        if st.button("🔮 Run What-If Simulation Agent", type="primary", key="ind_sim"):
            if not scenario.strip():
                st.warning("Enter a scenario first.")
            elif not all([
                st.session_state.profile,
                st.session_state.skill_gap,
                st.session_state.career_analysis,
                st.session_state.job_analysis,
                st.session_state.alignment,
                st.session_state.decision,
                st.session_state.market_intelligence,
                st.session_state.roadmap,
            ]):
                st.warning("Prepare the required workflow context first.")
            elif demo_is_active():
                result = copy.deepcopy(demo_data()["simulation"])
                result["scenario"] = scenario
                st.session_state.individual_result = result
                st.session_state.simulation = result
                st.success("Demo simulation loaded.")
            else:
                with st.spinner("Gemini is simulating the scenario..."):
                    result = run_live(
                        lambda: simulation_agent.analyze(
                            scenario,
                            st.session_state.profile,
                            st.session_state.skill_gap,
                            st.session_state.career_analysis,
                            st.session_state.job_analysis,
                            st.session_state.alignment,
                            st.session_state.decision,
                            st.session_state.market_intelligence,
                            st.session_state.roadmap,
                        )
                    )
                if result.get("status") == "success":
                    st.session_state.individual_result = result["simulation"]
                    st.session_state.simulation = result["simulation"]
                    st.success("What-If Simulation completed.")
                else:
                    st.error(result.get("message", "Simulation failed."))

    # --------------------------------------------------------
    # Re-evaluation
    # --------------------------------------------------------
    elif agent_key == "reevaluation":
        new_information = st.text_area(
            "New information / progress evidence",
            height=170,
            placeholder="Example: I completed a Docker project and deployed an ML API.",
            key="individual_reevaluation",
        )

        if st.button("🔄 Run Re-evaluation Agent", type="primary", key="ind_reeval"):
            if not new_information.strip():
                st.warning("Enter new information first.")
            elif not all([
                st.session_state.profile,
                st.session_state.skill_gap,
                st.session_state.career_analysis,
                st.session_state.job_analysis,
                st.session_state.alignment,
                st.session_state.decision,
                st.session_state.market_intelligence,
                st.session_state.roadmap,
            ]):
                st.warning("Prepare the required workflow context first.")
            elif demo_is_active():
                result = copy.deepcopy(demo_data()["reevaluation"])
                result["new_information"] = new_information
                st.session_state.individual_result = result
                st.session_state.reevaluation = result
                st.success("Demo re-evaluation loaded.")
            else:
                with st.spinner("Gemini is re-evaluating the career analysis..."):
                    result = run_live(
                        lambda: reevaluation_agent.analyze(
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
                    )
                if result.get("status") == "success":
                    st.session_state.individual_result = result["reevaluation"]
                    st.session_state.reevaluation = result["reevaluation"]
                    st.success("Re-evaluation completed.")
                else:
                    st.error(result.get("message", "Re-evaluation failed."))

    # --------------------------------------------------------
    # RESULT
    # --------------------------------------------------------
    if st.session_state.individual_result is not None:
        st.divider()
        st.header("📊 Individual Agent Result")
        show_result(st.session_state.individual_result)


# ============================================================
# RUN APP
# ============================================================

if st.session_state.mode == "Workflow":
    render_workflow()
else:
    render_individual()

st.divider()
show_status()

st.caption(
    "Gemini provides the reasoning layer. RAG provides contextual knowledge. "
    "The application uses normal program logic for navigation and validation, "
    "not hardcoded career decisions."
)
