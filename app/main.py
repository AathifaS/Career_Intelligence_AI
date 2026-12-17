import hashlib
import streamlit as st

MAX_JOB_DESCRIPTION_CHARS = 6000
MAX_SCENARIO_CHARS = 200
MAX_REEVALUATION_CHARS = 400

from app.services.resume_parser import extract_resume_text
from app.agents.profile_agent import profile_analysis_agent
from app.agents.job_skill_gap_agent import job_skill_gap_agent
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
    "execution_mode": "Guided Workflow",
    "individual_result": None,
    "individual_agent": None,
    "individual_scenario": "",
    "individual_new_information": "",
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


def _validate_resume_content(resume_text):
    """Reject documents that do not contain enough resume-like evidence."""
    import re

    text = re.sub(r"\s+", " ", resume_text or "").strip().lower()
    if len(text) < 100:
        return "The document contains too little readable text to verify that it is a resume. Please upload a complete resume."

    signals = {
        "education": [r"\beducation\b", r"\b(bachelor|master|b\.tech|m\.tech|b\.sc|m\.sc|ph\.?d)\b", r"\buniversity\b", r"\bcollege\b", r"\bdegree\b"],
        "skills": [r"\btechnical skills\b", r"\bskills\b", r"\bprogramming languages\b", r"\bpython\b", r"\bsql\b", r"\bmachine learning\b"],
        "experience": [r"\bwork experience\b", r"\bprofessional experience\b", r"\bemployment history\b", r"\binternship\b", r"\bworked as\b"],
        "projects": [r"\bprojects\b", r"\bacademic project\b", r"\bpersonal project\b", r"\bproject experience\b"],
        "certifications": [r"\bcertifications?\b", r"\blicenses?\b", r"\bcertified\b"],
        "resume_sections": [r"\bcareer objective\b", r"\bprofessional summary\b", r"\bprofile summary\b", r"\bcareer summary\b"],
    }
    matched = [
        category for category, patterns in signals.items()
        if any(re.search(pattern, text) for pattern in patterns)
    ]
    # Require multiple independent resume signals to avoid accepting essays
    # that happen to mention one skill or education-related word.
    if len(matched) < 2:
        return (
            "This document does not appear to contain enough resume sections. "
            "Please upload a resume that includes at least two areas such as education, skills, work experience, projects, or certifications."
        )
    return None


def _count_docx_pages(uploaded_file):
    """Return DOCX page count using Word or LibreOffice.

    Word is tried first via docx2pdf. If Word automation fails, the function
    tries LibreOffice (soffice). If neither renderer is available, raise an
    error so an unverified DOCX is never accepted as a validated resume.
    """
    import os
    import shutil
    import subprocess
    import tempfile
    from pypdf import PdfReader

    with tempfile.TemporaryDirectory(prefix="career_resume_pages_") as temp_dir:
        docx_path = os.path.join(temp_dir, "resume.docx")
        pdf_path = os.path.join(temp_dir, "resume.pdf")
        with open(docx_path, "wb") as file_handle:
            file_handle.write(uploaded_file.getvalue())

        errors = []

        # First try Microsoft Word via docx2pdf. Streamlit may execute this
        # function on a thread where COM has not been initialized, so initialize
        # COM explicitly before calling Word and release it afterwards.
        try:
            import pythoncom
            from docx2pdf import convert

            com_initialized = False
            try:
                pythoncom.CoInitialize()
                com_initialized = True
                convert(docx_path, pdf_path)
            finally:
                if com_initialized:
                    pythoncom.CoUninitialize()

            if os.path.isfile(pdf_path):
                return len(PdfReader(pdf_path).pages)
            errors.append("Microsoft Word did not create a PDF.")
        except Exception as exc:
            errors.append(f"Word conversion failed: {exc}")

        # Fallback to LibreOffice. It may be installed but missing from PATH,
        # which is common on Windows, so check standard installation folders too.
        soffice = shutil.which("soffice") or shutil.which("soffice.exe")
        if not soffice:
            program_roots = [
                os.environ.get("PROGRAMFILES", r"C:\Program Files"),
                os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"),
                os.environ.get("LOCALAPPDATA", ""),
            ]
            candidates = [
                os.path.join(root, "LibreOffice", "program", "soffice.exe")
                for root in program_roots if root
            ]
            candidates.extend([
                os.path.join(os.environ.get("PROGRAMFILES", r"C:\Program Files"), "LibreOffice", "program", "soffice.com"),
                os.path.join(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"), "LibreOffice", "program", "soffice.com"),
            ])
            soffice = next((candidate for candidate in candidates if os.path.isfile(candidate)), None)

        if soffice:
            try:
                result = subprocess.run(
                    [soffice, "--headless", "--convert-to", "pdf", "--outdir", temp_dir, docx_path],
                    capture_output=True,
                    text=True,
                    timeout=60,
                    check=False,
                )
                if result.returncode == 0 and os.path.isfile(pdf_path):
                    return len(PdfReader(pdf_path).pages)
                details = (result.stderr or result.stdout or "No conversion details returned.").strip()
                errors.append(f"LibreOffice conversion failed: {details}")
            except Exception as exc:
                errors.append(f"LibreOffice conversion failed: {exc}")
        else:
            errors.append("LibreOffice was not found on PATH.")

        raise RuntimeError(" ".join(errors))


def validate_and_extract_resume(uploaded_file):
    """Validate file type, two-page limit, readable text, and resume content.

    Returns extracted resume text, or a string beginning with ``ERROR:``.
    """
    import io

    filename = (getattr(uploaded_file, "name", "") or "").lower()
    if filename.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            page_count = len(PdfReader(io.BytesIO(uploaded_file.getvalue())).pages)
        except Exception as exc:
            return "ERROR: Could not read this PDF. Please upload a valid, text-based PDF resume."
        if page_count > 2:
            return f"ERROR: This PDF resume has {page_count} pages. Please upload a resume with no more than 2 pages."
    elif filename.endswith(".docx"):
        try:
            page_count = _count_docx_pages(uploaded_file)
        except Exception as exc:
            return (
                "ERROR: Could not verify the DOCX page count. Install Microsoft Word "
                "or LibreOffice and try again. The DOCX was not accepted because its "
                "page limit could not be verified. "
                f"Details: {exc}"
            )
        if page_count > 2:
            return f"ERROR: This DOCX resume has {page_count} pages. Please upload a resume with no more than 2 pages."
    else:
        return "ERROR: Unsupported file type. Please upload a PDF or DOCX resume."

    try:
        uploaded_file.seek(0)
        extracted = extract_resume_text(uploaded_file)
    except Exception as exc:
        return f"ERROR: Could not read this file. Please upload a valid PDF or DOCX resume. Details: {exc}"

    if not extracted or not extracted.strip():
        return "ERROR: Could not extract readable text. Scanned/image-only PDFs are not supported unless OCR is added. Please upload a text-based resume."
    if extracted.startswith("ERROR:"):
        return extracted
    if extracted == "Unsupported file type.":
        return "ERROR: Unsupported file type. Please upload a PDF or DOCX resume."

    validation_error = _validate_resume_content(extracted)
    if validation_error:
        return f"ERROR: {validation_error}"
    return extracted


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
        return "DEMO · Gemini off"
    return "LIVE · Gemini on"


def get_current_demo():
    """Return fresh demo fixtures without changing session state."""
    return get_demo_data()


# =========================================================
# APP HEADER / DEMO CONTROL
# =========================================================

# =========================================================
# FRONTEND V2 — GUIDED CAREER JOURNEY
# =========================================================
STAGES=[
    (1,"Profile","📄","resume_text"),
    (2,"Profile Intelligence","🧠","profile"),
    (3,"Career Paths","🧭","career_analysis"),
    (4,"Target Job","💼","job_analysis"),
    (5,"Skill Gap & Alignment","🎯","skill_gap"),
    (6,"Market Intelligence","🌐","market_intelligence"),
    (7,"Decision Engine","⚡","decision"),
    (8,"Career Roadmap","🗺️","roadmap"),
    (9,"What-If Simulation","🔮","simulation"),
    (10,"Re-evaluation","🔄","reevaluation")
]
if "current_stage" not in st.session_state: st.session_state.current_stage=1
if not 1 <= st.session_state.current_stage <= len(STAGES): st.session_state.current_stage=1
st.markdown("""
<style>
/* ==================== CAREER INTELLIGENCE V3 ==================== */
.block-container {
    max-width: 1380px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Clean app background */
[data-testid="stAppViewContainer"] {
    background: #f7f8fb;
}

[data-testid="stHeader"] {
    background: rgba(247,248,251,0.92);
}

/* Main hero */
.ci-hero {
    background: #111827;
    color: white;
    border-radius: 22px;
    padding: 30px 34px;
    margin-bottom: 18px;
    box-shadow: 0 12px 35px rgba(17,24,39,.10);
}
.ci-eyebrow {
    font-size: .72rem;
    letter-spacing: .14em;
    text-transform: uppercase;
    opacity: .62;
    font-weight: 700;
}
.ci-title {
    font-size: 2.15rem;
    line-height: 1.15;
    font-weight: 750;
    margin-top: 7px;
}
.ci-subtitle {
    font-size: .98rem;
    opacity: .72;
    margin-top: 8px;
}
.ci-status {
    display: inline-block;
    margin-top: 18px;
    padding: 7px 12px;
    border-radius: 999px;
    background: rgba(255,255,255,.09);
    border: 1px solid rgba(255,255,255,.13);
    font-size: .78rem;
}

/* Stage information */
.ci-stage-intro {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 16px;
    padding: 18px 20px;
    margin: 16px 0 22px 0;
}
.ci-stage-intro .label {
    font-size: .72rem;
    text-transform: uppercase;
    letter-spacing: .11em;
    color: #6b7280;
    font-weight: 700;
}
.ci-stage-intro .title {
    font-size: 1.15rem;
    font-weight: 700;
    color: #111827;
    margin-top: 4px;
}
.ci-stage-intro .desc {
    color: #6b7280;
    font-size: .9rem;
    margin-top: 3px;
}

.ci-project-title {
    text-align:center;
    font-size:2.15rem;
    font-weight:800;
    letter-spacing:-.04em;
    color:#111827;
    margin:0.1rem 0 0.15rem 0;
}
.ci-project-subtitle {
    text-align:center;
    color:#6b7280;
    font-size:.9rem;
    margin-bottom:1rem;
}
.ci-demo-bar {
    max-width:760px;
    margin:0 auto 1rem auto;
    padding:10px 14px;
    border:1px solid #e5e7eb;
    border-radius:14px;
    background:#ffffff;
}
/* Sidebar */
section[data-testid="stSidebar"] {
    background: #ffffff;
    border-right: 1px solid #e5e7eb;
}
section[data-testid="stSidebar"] .block-container {
    padding: 1.5rem 1rem;
}
.ci-side-brand {
    font-size: 1.08rem;
    font-weight: 750;
    color: #111827;
}
.ci-side-caption {
    color: #6b7280;
    font-size: .78rem;
    margin: 3px 0 18px 0;
}
.ci-side-section {
    font-size: .67rem;
    letter-spacing: .12em;
    text-transform: uppercase;
    color: #9ca3af;
    font-weight: 750;
    margin: 18px 0 7px 0;
}

/* Cards and metrics */
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 14px;
    padding: 14px 16px;
}
[data-testid="stExpander"] {
    border: 1px solid #e5e7eb;
    border-radius: 14px;
    background: white;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 14px;
    border-color: #e5e7eb;
    background: white;
}

/* Buttons */
.stButton > button {
    border-radius: 10px;
    min-height: 42px;
    font-weight: 600;
}

/* Progress */
[data-testid="stProgressBar"] > div > div {
    border-radius: 999px;
}

/* Color cards */
.ci-card-row { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; margin:12px 0 22px 0; }
.ci-mini-card { min-height:104px; padding:17px 18px; border-radius:17px; border:1px solid rgba(17,24,39,.07); box-shadow:0 7px 20px rgba(17,24,39,.055); }
.ci-mini-card .kicker { font-size:.68rem; font-weight:800; letter-spacing:.09em; text-transform:uppercase; opacity:.58; }
.ci-mini-card .value { font-size:1.05rem; font-weight:750; margin-top:8px; }
.ci-mini-card.blue { background:linear-gradient(135deg,#eef6ff,#f8fbff); color:#12345b; }
.ci-mini-card.purple { background:linear-gradient(135deg,#f4efff,#fbf9ff); color:#3d276e; }
.ci-mini-card.green { background:linear-gradient(135deg,#ecfbf4,#f8fffb); color:#14543a; }
.ci-mini-card.orange { background:linear-gradient(135deg,#fff5e8,#fffaf3); color:#70400d; }
.ci-mini-card.rose { background:linear-gradient(135deg,#fff0f3,#fff9fa); color:#762c3d; }
.ci-mini-card.cyan { background:linear-gradient(135deg,#eaf9fb,#f7fdfe); color:#124d58; }
.main h1, .main h2, .main h3 { letter-spacing:-.025em; }
.main h3 { margin-top:1.25rem; }
[data-testid="stFileUploader"] { background:#ffffff; border:1px dashed #b8c2d1; border-radius:16px; padding:8px; }
.stButton > button[kind="primary"] { background:linear-gradient(135deg,#2563eb,#4f46e5); border:0; color:white; box-shadow:0 7px 18px rgba(37,99,235,.20); }
hr { border-color:#e5e7eb; margin:1.4rem 0; }
@media (max-width:900px) { .ci-card-row { grid-template-columns:1fr; } }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="ci-project-title">CAREER INTELLIGENCE AI</div>', unsafe_allow_html=True)
st.markdown('<div class="ci-project-subtitle">Agentic AI-Based Autonomous Career Intelligence and Decision Support System</div>', unsafe_allow_html=True)

# Demo controls stay in the main area so they are always visible.
with st.container():
    demo_left, demo_mid, demo_right = st.columns([1, 1.4, 1])
    with demo_mid:
        if demo_is_active():
            if st.session_state.get("demo_data_loaded", False):
                st.success("🟢 Demo Mode ON · Data loaded")
            else:
                st.info("🟢 Demo Mode ON")
            d1, d2 = st.columns(2)
            with d1:
                if st.button("Load Demo Data", key="v4_load_demo", use_container_width=True):
                    load_demo_data()
                    st.rerun()
            with d2:
                if st.button("Turn Off", key="v4_turn_off_demo", use_container_width=True):
                    st.session_state.demo_mode = False
                    st.session_state.demo_data_loaded = False
                    for key in [
                        "profile", "skill_gap", "career_analysis", "retrieved_knowledge",
                        "job_analysis", "job_hash", "alignment", "decision",
                        "market_intelligence", "market_citations", "roadmap",
                        "simulation", "reevaluation"
                    ]:
                        if key in DEFAULT_STATE:
                            st.session_state[key] = DEFAULT_STATE[key]
                    st.rerun()
        else:
            if st.button("🧪 Turn On Demo Mode", key="v4_turn_on_demo", type="secondary", use_container_width=True):
                st.session_state.demo_mode = True
                st.session_state.demo_data_loaded = False
                st.rerun()

selected_execution_mode = st.radio(
    "Choose how to run the system",
    ["Guided Workflow", "Individual Agent"],
    horizontal=True,
    key="execution_mode_selector",
    index=["Guided Workflow", "Individual Agent"].index(
        st.session_state.get("execution_mode", "Guided Workflow")
        if st.session_state.get("execution_mode", "Guided Workflow") in ["Guided Workflow", "Individual Agent"]
        else "Guided Workflow"
    ),
)
st.session_state.execution_mode = selected_execution_mode

current_stage = st.session_state.current_stage
current_stage_name = STAGES[current_stage - 1][1]
current_stage_icon = STAGES[current_stage - 1][2]

# Keep the hero card synchronized with the active guided stage or selected agent.
agent_stage_map = {
    "Profile Analysis Agent": 2,
    "Career Path Agent (RAG)": 3,
    "Job Intelligence Agent": 4,
    "Job-Specific Skill Gap Agent": 5,
    "Career–Job Alignment Agent": 5,
    "Market Intelligence Agent": 6,
    "Career Decision Engine": 7,
    "Career Roadmap Agent": 8,
    "What-If Simulation Agent": 9,
    "Re-evaluation Agent": 10,
}
if st.session_state.execution_mode == "Individual Agent":
    selected_agent_for_card = st.session_state.get(
        "individual_agent_choice", "Profile Analysis Agent"
    )
    hero_title = selected_agent_for_card
    hero_icon = STAGES[agent_stage_map.get(selected_agent_for_card, 2) - 1][2]
    card_stage = agent_stage_map.get(selected_agent_for_card, 2)
else:
    hero_title = current_stage_name
    hero_icon = current_stage_icon
    card_stage = current_stage

st.markdown(f"""<div class="ci-hero"><div class="ci-title">{hero_icon} {hero_title}</div><div class="ci-status">{"DEMO · Gemini off" if demo_is_active() else "LIVE · Gemini on"}</div></div>""", unsafe_allow_html=True)

stage_cards={1:[("INPUT","Resume","blue"),("SOURCE","Profile","purple"),("BASE","Evidence","green")],2:[("AI","Profile","blue"),("FOCUS","Strengths","green"),("VIEW","Gaps","orange")],3:[("RAG","Career paths","purple"),("FIT","Directions","blue"),("EVIDENCE","Knowledge","green")],4:[("TARGET","Job role","blue"),("REQUIRED","Skills","orange"),("ROLE","Competencies","purple")],5:[("MATCH","Capabilities","green"),("GAPS","Development","orange"),("FIT","Alignment","blue")],6:[("LIVE","Market","cyan"),("EVIDENCE","Sources","blue"),("CONTEXT","Direction","purple")],7:[("PRIORITY","Actions","rose"),("EFFORT","Learning","orange"),("BENEFIT","Impact","green")],8:[("NOW","Immediate","blue"),("NEXT","Short term","purple"),("LATER","Long term","green")],9:[("SCENARIO","What if?","purple"),("IMPACT","Career + job","blue"),("CHANGE","Roadmap","orange")],10:[("INPUT","New evidence","cyan"),("CHANGE","Updated view","purple"),("NEXT","Action","green")]}
card_html='<div class="ci-card-row">'
for kicker,value,color in stage_cards[card_stage]:
    card_html += f'<div class="ci-mini-card {color}"><div class="kicker">{kicker}</div><div class="value">{value}</div></div>'
card_html += '</div>'
st.markdown(card_html, unsafe_allow_html=True)

with st.sidebar:
    if st.session_state.execution_mode == "Guided Workflow":
        st.markdown('<div class="ci-side-section">Journey</div>',unsafe_allow_html=True)
        for number,name,icon,state_key in STAGES:
            is_current=number==current_stage
            is_completed=number<current_stage
            label=f"{'●' if is_current else '✓' if is_completed else '○'}  {name}"
            if st.button(label,key=f"journey_{number}",use_container_width=True,disabled=(number>current_stage)):
                st.session_state.current_stage=number
                st.rerun()
    else:
        st.caption("Stage navigation is available in Guided Workflow mode.")

# =========================================================
# FRONTEND V2 STAGE 1 — PROFILE
# =========================================================
def render_stage_1():
    # STEP 1 — RESUME UPLOAD
    # =========================================================

    st.header(
        "📄 Step 1 — Upload Your Resume"
    )

    uploaded_file = st.file_uploader(
        "Upload your resume (PDF or DOCX, maximum 2 pages)",
        type=["pdf", "docx"],
        help=(
            "Upload one text-based PDF or DOCX resume. "
            "PDF and DOCX resumes must be no more than 2 pages. DOCX page counting requires Microsoft Word or LibreOffice. "
            "The document must contain resume sections such as education, skills, projects, or experience. "
            "Scanned/image-only PDFs are not supported unless OCR is added."
        ),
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

                resume_text = validate_and_extract_resume(uploaded_file)

            if not resume_text or not resume_text.strip():
                st.error(
                    "Could not extract readable text from the resume. "
                    "Please upload a valid text-based PDF or DOCX file."
                )

            elif resume_text.startswith("ERROR:"):
                # The resume parser returns clear validation errors for
                # oversized PDFs, unreadable files, and unsupported formats.
                st.error(resume_text.removeprefix("ERROR:").strip())

            elif resume_text == "Unsupported file type.":
                # Backward compatibility if an older parser is still in use.
                st.error(
                    "Unsupported file type. Please upload a PDF or DOCX resume."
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

    st.divider()
    nav_left, nav_right=st.columns([1,1])
    with nav_left:
        st.empty()
    with nav_right:
        if st.button("Continue →",key="continue_1",type="primary",use_container_width=True):
            if st.session_state.get("resume_text") is not None:
                st.session_state.current_stage=2
                st.rerun()
            else:
                st.warning("Complete the Profile step before continuing.")

# =========================================================
# FRONTEND V2 STAGE 2 — PROFILE INTELLIGENCE
# =========================================================


def render_stage_2():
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

    st.divider()
    nav_left, nav_right=st.columns([1,1])
    with nav_left:
        if st.button("← Back",key="back_2",use_container_width=True):
            st.session_state.current_stage=1
            st.rerun()
    with nav_right:
        if st.button("Continue →",key="continue_2",type="primary",use_container_width=True):
            if st.session_state.get("profile") is not None:
                st.session_state.current_stage=3
                st.rerun()
            else:
                st.warning("Complete the Profile Intelligence step before continuing.")

# =========================================================
# FRONTEND V2 STAGE 3 — SKILL GAP
# =========================================================


def render_stage_3():
    if st.session_state.profile is not None:

        st.divider()

        st.header(
            "🧭 Step 3 — Career Path Intelligence"
        )

        st.write(
            "This agent retrieves relevant career knowledge "
            "using semantic search and then uses Gemini to "
            "reason about possible career directions."
        )

        analyze_career = st.button(
            "🧭 Analyze Career Paths"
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

                    career_context = {
                        "current_skills": st.session_state.profile.get("technical_skills", []),
                        "skill_gaps": [],
                        "required_skill_areas": [],
                        "strength_areas": st.session_state.profile.get("strengths", [])
                    }

                    career_result = career_path_agent.analyze(
                        st.session_state.profile,
                        career_context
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
    # STAGE 3 NAVIGATION
    # =========================================================

    st.divider()
    nav_left, nav_right = st.columns([1, 1])
    with nav_left:
        if st.button("← Back", key="back_3", use_container_width=True):
            st.session_state.current_stage = 2
            st.rerun()
    with nav_right:
        if st.button("Continue →", key="continue_3", type="primary", use_container_width=True):
            if st.session_state.get("career_analysis") is not None:
                st.session_state.current_stage = 4
                st.rerun()
            else:
                st.warning("Complete the Career Paths step before continuing.")

# =========================================================
# FRONTEND V2 STAGE 5 — TARGET JOB
# =========================================================


def render_stage_4():
    st.divider()

    st.header(
        "💼 Step 4 — Target Job / Job Description"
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
        key="job_description_input",
        max_chars=MAX_JOB_DESCRIPTION_CHARS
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
    # STAGE 4 NAVIGATION
    # =========================================================
    # Navigation is intentionally outside the job-analysis display
    # block so Back/Continue always appear on Stage 4.
    st.divider()
    nav_left, nav_right = st.columns([1, 1])

    with nav_left:
        if st.button("← Back", key="back_4", use_container_width=True):
            st.session_state.current_stage = 3
            st.rerun()

    with nav_right:
        if st.button("Continue →", key="continue_4", type="primary", use_container_width=True):
            if st.session_state.get("job_analysis") is not None:
                st.session_state.current_stage = 5
                st.rerun()
            else:
                st.warning("Analyze the Target Job before continuing to Stage 5.")


# =========================================================
# FRONTEND V2 STAGE 6 — CAREER–JOB ALIGNMENT
# =========================================================


def render_stage_5():
    # Stage 5 must be visible immediately after the Target Job stage.
    # skill_gap is CREATED inside this stage, so it must not be a
    # prerequisite for rendering the stage itself.
    if (
        st.session_state.profile is not None
        and
        st.session_state.career_analysis is not None
        and
        st.session_state.job_analysis is not None
    ):

        st.divider()

        st.header(
            "🎯 Step 5 — Skill Gap & Career–Job Alignment"
        )

        st.write(
            "Compare the candidate profile with the selected job "
            "to identify matching capabilities and development gaps."
        )

        analyze_alignment = st.button(
            "🤝 Analyze Career–Job Alignment"
        )

        if analyze_alignment:

            if demo_is_active():
                demo = get_current_demo()
                st.session_state.alignment = demo["alignment"]
                st.session_state.skill_gap = demo["skill_gap"]
                st.success("🧪 Demo skill gap and career–job alignment loaded — Gemini was not called.")
            else:
                with st.spinner(
                    "Gemini is analyzing the career–job alignment..."
                ):

                    skill_gap_result = job_skill_gap_agent.analyze(
                        st.session_state.profile,
                        st.session_state.career_analysis,
                        st.session_state.job_analysis
                    )

                if skill_gap_result["status"] != "success":
                    st.error("Job-specific skill gap analysis failed.")
                    st.code(skill_gap_result.get("message", "Unknown error."))
                    return

                st.session_state.skill_gap = skill_gap_result["skill_gap"]

                # Show the job-specific skill-gap result even if the
                # following alignment call fails. This makes Stage 5
                # independently visible and debuggable.
                st.subheader("🧩 Job-Specific Skill Gap")

                skill_gap = st.session_state.skill_gap

                st.write(
                    skill_gap.get(
                        "overall_assessment",
                        "No overall skill-gap assessment available."
                    )
                )

                st.subheader("📚 Current Skills")
                current_skills = skill_gap.get("current_skills", [])
                if current_skills:
                    for skill in current_skills:
                        st.write(f"• {skill}")
                else:
                    st.write("No current skills identified.")

                st.subheader("🎯 Required Skill Areas")
                required_skill_areas = skill_gap.get(
                    "required_skill_areas", []
                )
                if required_skill_areas:
                    for skill in required_skill_areas:
                        st.write(f"• {skill}")
                else:
                    st.write("No required skill areas identified.")

                st.subheader("⚠️ Skill Gaps")
                skill_gaps = skill_gap.get("skill_gaps", [])
                if skill_gaps:
                    for gap in skill_gaps:
                        st.markdown(
                            f"### {gap.get('skill', 'Unknown skill')} "
                            f"({gap.get('importance', 'Not specified')})"
                        )
                        st.write(f"**Reason:** {gap.get('reason', 'Not available.')}")
                        st.write(
                            f"**Recommended Action:** "
                            f"{gap.get('recommended_action', 'Not available.')}"
                        )
                else:
                    st.write("No job-specific skill gaps identified.")

                st.subheader("💪 Strength Areas")
                strength_areas = skill_gap.get("strength_areas", [])
                if strength_areas:
                    for strength in strength_areas:
                        st.write(f"• {strength}")
                else:
                    st.write("No specific strength areas identified.")

                st.divider()

                with st.spinner("Gemini is comparing the candidate with the selected job..."):
                    alignment_result = career_job_alignment_agent.analyze(
                        st.session_state.profile,
                        st.session_state.skill_gap,
                        st.session_state.career_analysis,
                        st.session_state.job_analysis
                    )

                if alignment_result["status"] == "success":
                    st.session_state.alignment = alignment_result["alignment"]

                    st.success("Skill gap and career–job alignment completed!")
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
            "🎯 Skill Gap & Career–Job Alignment Results"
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
    # STAGE 5 NAVIGATION
    # =========================================================

    st.divider()
    nav_left, nav_right = st.columns([1, 1])

    with nav_left:
        if st.button("← Back", key="back_5", use_container_width=True):
            st.session_state.current_stage = 4
            st.rerun()

    with nav_right:
        if st.button("Continue →", key="continue_5", type="primary", use_container_width=True):
            # In Demo Mode, make sure the Stage 6 prerequisites are present
            # even if the user reached Stage 5 through a partially completed
            # demo session. Demo Mode must follow the same visible workflow:
            # Stage 5 -> Stage 6 -> Analyze -> Stage 7.
            if demo_is_active():
                demo = get_current_demo()
                for key in [
                    "profile",
                    "career_analysis",
                    "job_analysis",
                    "skill_gap",
                    "alignment",
                ]:
                    if st.session_state.get(key) is None and key in demo:
                        st.session_state[key] = demo[key]
                st.session_state.current_stage = 6
                st.rerun()
            elif st.session_state.get("skill_gap") is not None:
                st.session_state.current_stage = 6
                st.rerun()
            else:
                st.warning("Complete the Skill Gap step before continuing.")

# =========================================================
# FRONTEND V2 STAGE 7 — DECISION ENGINE
# =========================================================


def render_stage_6():
    """
    Stage 6 — Market Intelligence.

    IMPORTANT:
    The stage must always render its content area. Previously the whole
    Market Intelligence UI was placed inside a prerequisite `if` block.
    When even one prerequisite was missing, Streamlit displayed only the
    stage header/cards and the Back/Continue buttons, which looked like a
    blank page.
    """

    # ---------------------------------------------------------
    # CHECK PREREQUISITES WITHOUT HIDING THE PAGE
    # Market Intelligence uses profile, career path, target job, and
    # job-specific skill-gap data. It does not require the alignment
    # object, because the market agent does not consume it.
    # ---------------------------------------------------------
    required_state = {
        "Profile Intelligence": st.session_state.get("profile"),
        "Career Paths": st.session_state.get("career_analysis"),
        "Target Job": st.session_state.get("job_analysis"),
        "Skill Gap": st.session_state.get("skill_gap"),
    }

    # Demo Mode is an isolated end-to-end demonstration. If a demo
    # prerequisite is missing because the session was partially reset,
    # restore the demo prerequisite data here. Do NOT restore the market
    # result yet -- that must happen only when the user clicks
    # "Analyze Market Intelligence".
    if demo_is_active():
        demo = get_current_demo()
        for key in ["profile", "career_analysis", "job_analysis", "skill_gap"]:
            if st.session_state.get(key) is None and key in demo:
                st.session_state[key] = demo[key]

        required_state = {
            "Profile Intelligence": st.session_state.get("profile"),
            "Career Paths": st.session_state.get("career_analysis"),
            "Target Job": st.session_state.get("job_analysis"),
            "Skill Gap": st.session_state.get("skill_gap"),
        }

    missing = [
        name for name, value in required_state.items()
        if value is None
    ]

    st.divider()
    st.header("🌐 Step 6 — Market Intelligence Agent")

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

    # ---------------------------------------------------------
    # ANALYSIS BUTTON
    # ---------------------------------------------------------
    analyze_market = st.button(
        "🌐 Analyze Market Intelligence",
        key="analyze_market_intelligence",
        type="primary",
        use_container_width=True,
        disabled=bool(missing) and not demo_is_active(),
    )

    if missing and not demo_is_active():
        st.warning(
            "Complete the following step(s) before running Market Intelligence: "
            + ", ".join(missing)
        )

    if analyze_market:

        if demo_is_active():
            # Demo workflow: clicking Analyze is the action that creates
            # the Stage 6 result. No Gemini call and no live web search.
            demo = get_current_demo()
            st.session_state.market_intelligence = demo["market_intelligence"]
            st.session_state.market_citations = []
            st.success(
                "🧪 Demo market intelligence loaded — Gemini and live search were not called."
            )
        else:
            with st.spinner(
                "Searching current market information and analyzing evidence..."
            ):
                market_result = market_intelligence_agent.analyze(
                    st.session_state.profile,
                    st.session_state.skill_gap,
                    st.session_state.career_analysis,
                    st.session_state.job_analysis,
                )

            if market_result["status"] == "success":
                st.session_state.market_intelligence = market_result["market_intelligence"]
                st.session_state.market_citations = market_result.get("citations", [])
                st.success("Market intelligence analysis completed successfully!")
            else:
                st.error("Market intelligence analysis failed.")
                st.code(market_result.get("message", "Unknown error."))

    # ---------------------------------------------------------
    # DISPLAY MARKET INTELLIGENCE RESULTS
    # ---------------------------------------------------------
    if st.session_state.get("market_intelligence") is not None:

        market = st.session_state.market_intelligence

        st.divider()
        st.header("🌐 Market Intelligence Results")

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
        in_demand = market.get("in_demand_skill_areas", [])
        if in_demand:
            for item in in_demand:
                st.write(f"• {item}")
        else:
            st.write("No supported skill areas identified.")

        st.subheader("🛠️ Relevant Technologies")
        technologies = market.get("relevant_technologies", [])
        if technologies:
            for item in technologies:
                st.write(f"• {item}")
        else:
            st.write("No supported technologies identified.")

        st.subheader("📈 Industry Trends")
        trends = market.get("industry_trends", [])
        if trends:
            for item in trends:
                st.write(f"• {item}")
        else:
            st.write("No current trends identified.")

        st.subheader("👤 Candidate Relevance")
        candidate_relevance = market.get("candidate_relevance", [])
        if candidate_relevance:
            for item in candidate_relevance:
                st.markdown(f"### {item.get('area', 'Unknown area')}")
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
        considerations = market.get("market_considerations", [])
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
        citations = st.session_state.get("market_citations", [])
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
    else:
        st.divider()
        st.info(
            "Your market analysis has not been generated yet. "
            "Click **Analyze Market Intelligence** above to run Stage 6."
        )

    # ---------------------------------------------------------
    # NAVIGATION
    # ---------------------------------------------------------
    st.divider()
    nav_left, nav_right = st.columns([1, 1])

    with nav_left:
        if st.button(
            "← Back",
            key="back_6",
            use_container_width=True,
        ):
            st.session_state.current_stage = 5
            st.rerun()

    with nav_right:
        if st.button(
            "Continue →",
            key="continue_6",
            type="primary",
            use_container_width=True,
        ):
            if st.session_state.get("market_intelligence") is not None:
                st.session_state.current_stage = 7
                st.rerun()
            else:
                st.warning(
                    "Analyze Market Intelligence before continuing to the Decision Engine."
                )


def render_stage_7():
    if (
        st.session_state.profile is not None
        and st.session_state.skill_gap is not None
        and st.session_state.career_analysis is not None
        and st.session_state.job_analysis is not None
        and st.session_state.alignment is not None
        and st.session_state.market_intelligence is not None
    ):

        st.divider()

        st.header("⚡ Step 7 — Career Decision Engine")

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

    st.divider()
    nav_left, nav_right=st.columns([1,1])
    with nav_left:
        if st.button("← Back",key="back_7",use_container_width=True):
            st.session_state.current_stage=6
            st.rerun()
    with nav_right:
        if st.button("Continue →",key="continue_7",type="primary",use_container_width=True):
            if st.session_state.get("decision") is not None:
                st.session_state.current_stage=8
                st.rerun()
            else:
                st.warning("Complete the Decision Engine step before continuing.")

# =========================================================
# FRONTEND V2 STAGE 8 — MARKET INTELLIGENCE
# =========================================================


def render_stage_8():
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
            "🗺️ Step 8 — AI Career Roadmap Agent"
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

    st.divider()
    nav_left, nav_right=st.columns([1,1])
    with nav_left:
        if st.button("← Back",key="back_9",use_container_width=True):
            st.session_state.current_stage=7
            st.rerun()
    with nav_right:
        if st.button("Continue →",key="continue_9",type="primary",use_container_width=True):
            if st.session_state.get("roadmap") is not None:
                st.session_state.current_stage=9
                st.rerun()
            else:
                st.warning("Complete the Career Roadmap step before continuing.")

# =========================================================
# FRONTEND V2 STAGE 10 — WHAT-IF SIMULATION
# =========================================================


def render_stage_9():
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
        st.header("🧪 Step 9 — What-If / Career Simulation Agent")
        st.write("Test a hypothetical career-development scenario without changing the candidate's actual profile or saved analysis.")
        scenario = st.text_area("What-if scenario", height=150, placeholder="Example: What if I learn Docker and AWS and build one end-to-end deployed machine learning project?", key="simulation_scenario_input", max_chars=MAX_SCENARIO_CHARS)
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

    st.divider()
    nav_left, nav_right=st.columns([1,1])
    with nav_left:
        if st.button("← Back",key="back_10",use_container_width=True):
            st.session_state.current_stage=8
            st.rerun()
    with nav_right:
        if st.button("Continue →",key="continue_10",type="primary",use_container_width=True):
            if st.session_state.get("simulation") is not None:
                st.session_state.current_stage=10
                st.rerun()
            else:
                st.warning("Complete the What-If Simulation step before continuing.")

# =========================================================
# FRONTEND V2 STAGE 11 — RE-EVALUATION
# =========================================================


def render_stage_10():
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
        st.header("🔄 🔄 Step 10 — Re-evaluation Agent")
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
            max_chars=MAX_REEVALUATION_CHARS,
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

    st.divider()
    nav_left, nav_right=st.columns([1,1])
    with nav_left:
        if st.button("← Back",key="back_11",use_container_width=True):
            st.session_state.current_stage=9
            st.rerun()
    with nav_right:
        st.success("Journey complete — review the System Status below.")




# =========================================================
# INDEPENDENT AGENT + COMPLETE WORKFLOW RUNNERS
# These use the same agent objects and state keys as the guided UI.
# =========================================================

def _live_call(callable_fn):
    """Run an agent safely and return its normal result dictionary."""
    try:
        return callable_fn()
    except Exception as exc:
        return {"status": "error", "message": str(exc)}


def _ensure_profile(resume_text):
    if st.session_state.get("profile") is not None:
        return True
    if not resume_text or not resume_text.strip():
        st.warning("Upload a resume and extract its text first.")
        return False
    if demo_is_active():
        st.session_state.profile = get_current_demo()["profile"]
        return True
    result = _live_call(lambda: profile_analysis_agent.analyze(resume_text))
    if result.get("status") == "success":
        st.session_state.profile = result["profile"]
        return True
    st.error(result.get("message", "Profile analysis failed."))
    return False


def _ensure_career(resume_text):
    if st.session_state.get("career_analysis") is not None:
        return True
    if not _ensure_profile(resume_text):
        return False
    if demo_is_active():
        demo = get_current_demo()
        st.session_state.career_analysis = demo["career_analysis"]
        st.session_state.retrieved_knowledge = demo.get("retrieved_knowledge", [])
        return True
    profile = st.session_state.profile
    career_context = {
        "current_skills": profile.get("technical_skills", []),
        "skill_gaps": [],
        "required_skill_areas": [],
        "strength_areas": profile.get("strengths", []),
    }
    result = _live_call(lambda: career_path_agent.analyze(profile, career_context))
    if result.get("status") == "success":
        st.session_state.career_analysis = result["career_analysis"]
        st.session_state.retrieved_knowledge = result.get("retrieved_knowledge", [])
        return True
    st.error(result.get("message", "Career path analysis failed."))
    return False


def _ensure_job(job_description):
    if not job_description or not job_description.strip():
        st.warning("Paste a target job description first.")
        return False
    current_hash = hashlib.sha256(job_description.encode("utf-8")).hexdigest()
    if st.session_state.get("job_analysis") is not None and st.session_state.get("job_hash") == current_hash:
        return True
    if demo_is_active():
        st.session_state.job_analysis = get_current_demo()["job_analysis"]
        st.session_state.job_hash = current_hash
        return True
    result = _live_call(lambda: job_intelligence_agent.analyze(job_description))
    if result.get("status") == "success":
        st.session_state.job_analysis = result["job_analysis"]
        st.session_state.job_hash = current_hash
        # Downstream outputs depend on the target job, so invalidate them.
        for key in ["skill_gap", "alignment", "decision", "market_intelligence", "roadmap", "simulation", "reevaluation"]:
            st.session_state[key] = DEFAULT_STATE[key]
        st.session_state.market_citations = []
        return True
    st.error(result.get("message", "Job intelligence analysis failed."))
    return False


def _ensure_skill_gap(resume_text, job_description):
    if not (_ensure_profile(resume_text) and _ensure_career(resume_text) and _ensure_job(job_description)):
        return False
    if st.session_state.get("skill_gap") is not None:
        return True
    if demo_is_active():
        st.session_state.skill_gap = get_current_demo()["skill_gap"]
        return True
    result = _live_call(lambda: job_skill_gap_agent.analyze(
        st.session_state.profile, st.session_state.career_analysis, st.session_state.job_analysis
    ))
    if result.get("status") == "success":
        st.session_state.skill_gap = result["skill_gap"]
        return True
    st.error(result.get("message", "Job-specific skill-gap analysis failed."))
    return False


def _ensure_alignment(resume_text, job_description):
    if not _ensure_skill_gap(resume_text, job_description):
        return False
    if st.session_state.get("alignment") is not None:
        return True
    if demo_is_active():
        st.session_state.alignment = get_current_demo()["alignment"]
        return True
    result = _live_call(lambda: career_job_alignment_agent.analyze(
        st.session_state.profile, st.session_state.skill_gap,
        st.session_state.career_analysis, st.session_state.job_analysis
    ))
    if result.get("status") == "success":
        st.session_state.alignment = result["alignment"]
        return True
    st.error(result.get("message", "Career-job alignment failed."))
    return False


def _ensure_market(resume_text, job_description):
    if not _ensure_skill_gap(resume_text, job_description):
        return False
    if st.session_state.get("market_intelligence") is not None:
        return True
    if demo_is_active():
        st.session_state.market_intelligence = get_current_demo()["market_intelligence"]
        st.session_state.market_citations = []
        return True
    result = _live_call(lambda: market_intelligence_agent.analyze(
        st.session_state.profile, st.session_state.skill_gap,
        st.session_state.career_analysis, st.session_state.job_analysis
    ))
    if result.get("status") == "success":
        st.session_state.market_intelligence = result["market_intelligence"]
        st.session_state.market_citations = result.get("citations", [])
        return True
    st.error(result.get("message", "Market intelligence analysis failed."))
    return False


def _ensure_decision(resume_text, job_description):
    if not _ensure_alignment(resume_text, job_description):
        return False
    if st.session_state.get("decision") is not None:
        return True
    if demo_is_active():
        st.session_state.decision = get_current_demo()["decision"]
        return True
    result = _live_call(lambda: decision_engine.analyze(
        st.session_state.profile, st.session_state.skill_gap,
        st.session_state.career_analysis, st.session_state.job_analysis,
        st.session_state.alignment
    ))
    if result.get("status") == "success":
        st.session_state.decision = result["decision"]
        return True
    st.error(result.get("message", "Career decision generation failed."))
    return False


def _ensure_roadmap(resume_text, job_description):
    if not (_ensure_market(resume_text, job_description) and _ensure_decision(resume_text, job_description)):
        return False
    if st.session_state.get("roadmap") is not None:
        return True
    if demo_is_active():
        st.session_state.roadmap = get_current_demo()["roadmap"]
        return True
    result = _live_call(lambda: career_roadmap_agent.generate(
        st.session_state.profile, st.session_state.skill_gap,
        st.session_state.career_analysis, st.session_state.job_analysis,
        st.session_state.alignment, st.session_state.decision,
        st.session_state.market_intelligence
    ))
    if result.get("status") == "success":
        st.session_state.roadmap = result["roadmap"]
        return True
    st.error(result.get("message", "Career roadmap generation failed."))
    return False


def _ensure_resume_based_roadmap(resume_text):
    """Generate a general career roadmap from resume/profile evidence only.

    This is used only in Individual Agent mode. The Guided Workflow keeps
    its existing full-context roadmap behavior and UI.
    """
    if not (_ensure_profile(resume_text) and _ensure_career(resume_text)):
        return False
    if demo_is_active():
        st.session_state.roadmap = get_current_demo()["roadmap"]
        return True
    result = _live_call(lambda: career_roadmap_agent.generate(
        st.session_state.profile,
        st.session_state.get("skill_gap") or {},
        st.session_state.career_analysis,
        st.session_state.get("job_analysis") or {},
        st.session_state.get("alignment") or {},
        st.session_state.get("decision") or {},
        st.session_state.get("market_intelligence") or {},
    ))
    if result.get("status") == "success":
        st.session_state.roadmap = result["roadmap"]
        return True
    st.error(result.get("message", "Career roadmap generation failed."))
    return False


def _read_resume_for_runner(key_prefix):
    uploaded = st.file_uploader(
        "Upload resume (PDF or DOCX)", type=["pdf", "docx"], key=f"{key_prefix}_resume_upload"
    )
    if uploaded is not None:
        if st.button("📖 Extract Resume Text", key=f"{key_prefix}_extract_resume"):
            with st.spinner("Extracting resume text..."):
                extracted = validate_and_extract_resume(uploaded)
            if not extracted or not extracted.strip() or extracted.startswith("ERROR:") or extracted == "Unsupported file type.":
                st.error(extracted.removeprefix("ERROR:").strip() if extracted else "Could not extract readable resume text.")
            else:
                new_hash = get_file_hash(uploaded)
                if st.session_state.get("resume_hash") != new_hash:
                    for key in ["profile", "skill_gap", "career_analysis", "retrieved_knowledge", "alignment", "decision", "market_intelligence", "market_citations", "roadmap", "simulation", "reevaluation"]:
                        st.session_state[key] = DEFAULT_STATE[key]
                st.session_state.resume_text = extracted
                st.session_state.resume_hash = new_hash
                st.success("Resume text extracted and saved.")
    if st.session_state.get("resume_text"):
        with st.expander("View saved resume text"):
            st.text(st.session_state.resume_text)
    return st.session_state.get("resume_text")


def _render_agent_result(result):
    """Render agent output as readable sections rather than raw JSON lists."""
    if result is None:
        st.info("No result yet. Run the selected agent to display its output here.")
        return

    def render_value(key, value):
        normalized_key = str(key).lower().replace("-", "_").replace(" ", "_")
        title = str(key).replace("_", " ").replace("-", " ").title()

        if value is None or value == "":
            st.caption("Not available")
        elif isinstance(value, dict):
            for nested_key, nested_value in value.items():
                render_value(nested_key, nested_value)
        elif isinstance(value, list):
            if not value:
                st.caption("No details available")
            elif all(not isinstance(item, (dict, list)) for item in value):
                # Skills look cleaner on one line; education and other lists are bullets.
                if "skill" in normalized_key:
                    st.write(" · ".join(str(item) for item in value))
                else:
                    for item in value:
                        st.markdown(f"- {item}")
            else:
                for index, item in enumerate(value, start=1):
                    if isinstance(item, dict):
                        st.markdown(f"**{title} {index}**")
                        for nested_key, nested_value in item.items():
                            render_value(nested_key, nested_value)
                    elif isinstance(item, list):
                        for nested_item in item:
                            st.markdown(f"- {nested_item}")
                    else:
                        st.markdown(f"- {item}")
        else:
            st.write(value)

    if isinstance(result, dict):
        for key, value in result.items():
            # Avoid an extra heading for status/message metadata unless it has content.
            title = str(key).replace("_", " ").replace("-", " ").title()
            st.subheader(title)
            render_value(key, value)
    elif isinstance(result, list):
        render_value("Results", result)
    else:
        st.write(result)


def render_individual_agent_mode():
    st.header("🧩 Individual Agent Execution")
    st.write("Select an agent first. Only the inputs required by that agent will appear; prerequisite agents run automatically when their results are missing.")

    agents = {
        "Profile Analysis Agent": "profile",
        "Career Path Agent (RAG)": "career",
        "Job Intelligence Agent": "job",
        "Job-Specific Skill Gap Agent": "skill_gap",
        "Career–Job Alignment Agent": "alignment",
        "Market Intelligence Agent": "market",
        "Career Decision Engine": "decision",
        "Career Roadmap Agent": "roadmap",
        "What-If Simulation Agent": "simulation",
        "Re-evaluation Agent": "reevaluation",
    }

    # Keep the agent selector first so the form adapts to the chosen agent.
    selected = st.selectbox(
        "Select agent to run",
        list(agents.keys()),
        key="individual_agent_choice",
    )
    agent_key = agents[selected]
    if st.session_state.get("individual_agent") != selected:
        st.session_state.individual_agent = selected
        st.session_state.individual_result = None

    resume_required = agent_key in {
        "profile", "career", "skill_gap", "alignment", "market",
        "decision", "roadmap", "simulation", "reevaluation"
    }
    # Only agents that directly analyze a specific job require a JD.
    # Market intelligence, career decisions, what-if simulation, and
    # re-evaluation can run from career/profile context without a JD.
    job_required = agent_key in {"job", "skill_gap", "alignment"}

    prerequisite_text = {
        "profile": "Prerequisite: Resume text. No job description is needed.",
        "career": "Prerequisite: Resume/profile analysis. Uses the career knowledge base (RAG); no job description is needed.",
        "job": "Prerequisite: A target job description. Resume upload is not required.",
        "skill_gap": "Prerequisites: Resume/profile, career-path context, and a target job description. Missing upstream analyses run automatically.",
        "alignment": "Prerequisites: Resume/profile, career-path analysis, job analysis, and job-specific skill gaps. A job description is required.",
        "market": "Prerequisites: Resume/profile and career-path analysis. Uses existing job-specific results if available; a job description is optional.",
        "decision": "Prerequisites: Resume/profile and career-path analysis. Uses existing skill-gap, job, and alignment results when available; a job description is optional.",
        "roadmap": "Prerequisites: Resume/profile and career-path analysis. This individual-agent option builds a general roadmap without asking for a job description.",
        "simulation": "Prerequisites: Resume/profile, career-path analysis, and a roadmap. Existing job-specific results are used if available; no job description is required. Enter a short what-if scenario below.",
        "reevaluation": "Prerequisites: Resume/profile, career-path analysis, and a roadmap. Existing job-specific results are used if available; no job description is required. Enter the new evidence below.",
    }
    st.caption(prerequisite_text[agent_key])

    if resume_required:
        resume_text = _read_resume_for_runner("individual")
    else:
        resume_text = st.session_state.get("resume_text")

    job_description = ""
    if job_required:
        job_description = st.text_area(
            "Target job description",
            height=180,
            key="individual_job_description_input",
            placeholder="Paste the job description here. Include responsibilities, required skills, and qualifications.",
            max_chars=MAX_JOB_DESCRIPTION_CHARS,
        )

    scenario = ""
    if agent_key == "simulation":
        scenario = st.text_area(
            "What-if scenario (maximum 200 characters)",
            height=90,
            key="individual_scenario_input",
            placeholder="Example: What if I learn Docker and deploy an ML API?",
            max_chars=MAX_SCENARIO_CHARS,
        )

    new_information = ""
    if agent_key == "reevaluation":
        new_information = st.text_area(
            "New information for re-evaluation (maximum 400 characters)",
            height=90,
            key="individual_new_information_input",
            placeholder="Example: I completed a Docker project and deployed an ML API.",
            max_chars=MAX_REEVALUATION_CHARS,
        )

    if st.button(f"▶ Run {selected}", type="primary", key="run_selected_individual_agent"):
        st.session_state.individual_result = None
        with st.spinner("Preparing the required context and running the selected agent..."):
            ok = True
            if agent_key == "profile":
                ok = _ensure_profile(resume_text)
            elif agent_key == "career":
                ok = _ensure_career(resume_text)
            elif agent_key == "job":
                ok = _ensure_job(job_description)
            elif agent_key == "skill_gap":
                ok = _ensure_skill_gap(resume_text, job_description)
            elif agent_key == "alignment":
                ok = _ensure_alignment(resume_text, job_description)
            elif agent_key == "market":
                ok = _ensure_profile(resume_text) and _ensure_career(resume_text)
                if ok and st.session_state.get("market_intelligence") is None:
                    if demo_is_active():
                        st.session_state.market_intelligence = get_current_demo()["market_intelligence"]
                        st.session_state.market_citations = []
                    else:
                        result = _live_call(lambda: market_intelligence_agent.analyze(
                            st.session_state.profile,
                            st.session_state.get("skill_gap") or {},
                            st.session_state.career_analysis,
                            st.session_state.get("job_analysis") or {},
                        ))
                        if result.get("status") == "success":
                            st.session_state.market_intelligence = result["market_intelligence"]
                            st.session_state.market_citations = result.get("citations", [])
                        else:
                            st.error(result.get("message", "Market intelligence analysis failed."))
                            ok = False
            elif agent_key == "decision":
                ok = _ensure_profile(resume_text) and _ensure_career(resume_text)
                if ok and st.session_state.get("decision") is None:
                    if demo_is_active():
                        st.session_state.decision = get_current_demo()["decision"]
                    else:
                        result = _live_call(lambda: decision_engine.analyze(
                            st.session_state.profile,
                            st.session_state.get("skill_gap") or {},
                            st.session_state.career_analysis,
                            st.session_state.get("job_analysis") or {},
                            st.session_state.get("alignment") or {},
                        ))
                        if result.get("status") == "success":
                            st.session_state.decision = result["decision"]
                        else:
                            st.error(result.get("message", "Career decision generation failed."))
                            ok = False
            elif agent_key == "roadmap":
                ok = _ensure_resume_based_roadmap(resume_text)
            elif agent_key in ("simulation", "reevaluation"):
                # Use profile/career context and a general roadmap. Job-specific
                # results are passed through when already available, but a JD is optional.
                ok = _ensure_profile(resume_text) and _ensure_career(resume_text)
                if ok:
                    ok = _ensure_resume_based_roadmap(resume_text)
                if ok and agent_key == "simulation":
                    if not scenario.strip():
                        st.warning("Enter a what-if scenario before running Simulation.")
                        ok = False
                    elif demo_is_active():
                        output = dict(get_current_demo()["simulation"])
                        output["scenario"] = scenario
                        st.session_state.simulation = output
                    else:
                        result = _live_call(lambda: simulation_agent.analyze(
                            scenario, st.session_state.profile, st.session_state.get("skill_gap") or {},
                            st.session_state.career_analysis, st.session_state.get("job_analysis") or {},
                            st.session_state.get("alignment") or {}, st.session_state.get("decision") or {},
                            st.session_state.get("market_intelligence") or {}, st.session_state.roadmap
                        ))
                        if result.get("status") == "success":
                            st.session_state.simulation = result["simulation"]
                        else:
                            st.error(result.get("message", "Simulation failed."))
                            ok = False
                elif ok and agent_key == "reevaluation":
                    if not new_information.strip():
                        st.warning("Enter new information before running Re-evaluation.")
                        ok = False
                    elif demo_is_active():
                        output = dict(get_current_demo()["reevaluation"])
                        output["new_information"] = new_information
                        st.session_state.reevaluation = output
                    else:
                        result = _live_call(lambda: reevaluation_agent.analyze(
                            new_information, st.session_state.profile, st.session_state.get("skill_gap") or {},
                            st.session_state.career_analysis, st.session_state.get("job_analysis") or {},
                            st.session_state.get("alignment") or {}, st.session_state.get("decision") or {},
                            st.session_state.get("market_intelligence") or {}, st.session_state.roadmap
                        ))
                        if result.get("status") == "success":
                            st.session_state.reevaluation = result["reevaluation"]
                        else:
                            st.error(result.get("message", "Re-evaluation failed."))
                            ok = False
            if ok:
                state_key = {
                    "profile": "profile", "career": "career_analysis", "job": "job_analysis",
                    "skill_gap": "skill_gap", "alignment": "alignment", "market": "market_intelligence",
                    "decision": "decision", "roadmap": "roadmap", "simulation": "simulation",
                    "reevaluation": "reevaluation"
                }[agent_key]
                st.session_state.individual_result = st.session_state.get(state_key)
                st.success(f"{selected} completed.")

    st.divider()
    st.subheader("Selected Agent Output")
    _render_agent_result(st.session_state.get("individual_result"))


def render_complete_workflow_mode():
    st.header("🚀 Complete Workflow Runner")
    st.write("This runs the full agent chain in dependency order. It reuses successful saved results when available and stops if any agent reports an error.")
    resume_text = _read_resume_for_runner("complete_workflow")
    job_description = st.text_area(
        "Target job description", height=220, key="complete_workflow_job_description",
        placeholder="Paste the full target job description...",
        max_chars=MAX_JOB_DESCRIPTION_CHARS
    )
    scenario = st.text_area(
        "What-if scenario", height=90, key="complete_workflow_scenario",
        placeholder="Example: What if I learn Docker and deploy an ML API?",
        max_chars=MAX_SCENARIO_CHARS
    )
    new_information = st.text_area(
        "New information for re-evaluation", height=90, key="complete_workflow_new_information",
        placeholder="Example: I completed a Docker project and deployed an ML API.",
        max_chars=MAX_REEVALUATION_CHARS
    )
    if st.button("▶ Run Complete Workflow", type="primary", use_container_width=True, key="run_complete_workflow"):
        if not resume_text or not resume_text.strip():
            st.warning("Upload and extract a resume first.")
        elif not job_description.strip():
            st.warning("Paste a target job description first.")
        elif not scenario.strip():
            st.warning("Enter a what-if scenario first.")
        elif not new_information.strip():
            st.warning("Enter new information for re-evaluation first.")
        else:
            progress = st.progress(0)
            status = st.empty()
            steps = [
                ("Profile analysis", lambda: _ensure_profile(resume_text)),
                ("Career path analysis (RAG)", lambda: _ensure_career(resume_text)),
                ("Job intelligence", lambda: _ensure_job(job_description)),
                ("Job-specific skill gap", lambda: _ensure_skill_gap(resume_text, job_description)),
                ("Career–job alignment", lambda: _ensure_alignment(resume_text, job_description)),
                ("Market intelligence", lambda: _ensure_market(resume_text, job_description)),
                ("Decision engine", lambda: _ensure_decision(resume_text, job_description)),
                ("Career roadmap", lambda: _ensure_roadmap(resume_text, job_description)),
            ]
            all_ok = True
            for index, (label, operation) in enumerate(steps, start=1):
                status.info(f"Step {index}/{len(steps)}: {label}")
                if not operation():
                    all_ok = False
                    status.error(f"Stopped at {label}. Fix the error before continuing.")
                    break
                progress.progress(index / (len(steps) + 2))
            if all_ok:
                if demo_is_active():
                    demo = get_current_demo()
                    simulation = dict(demo["simulation"]); simulation["scenario"] = scenario
                    reevaluation = dict(demo["reevaluation"]); reevaluation["new_information"] = new_information
                    st.session_state.simulation = simulation
                    st.session_state.reevaluation = reevaluation
                else:
                    status.info("Running What-If Simulation...")
                    simulation_result = _live_call(lambda: simulation_agent.analyze(
                        scenario, st.session_state.profile, st.session_state.skill_gap,
                        st.session_state.career_analysis, st.session_state.job_analysis,
                        st.session_state.alignment, st.session_state.decision,
                        st.session_state.market_intelligence, st.session_state.roadmap
                    ))
                    if simulation_result.get("status") != "success":
                        st.error(simulation_result.get("message", "Simulation failed.")); all_ok = False
                    else:
                        st.session_state.simulation = simulation_result["simulation"]
                    if all_ok:
                        status.info("Running Re-evaluation...")
                        reevaluation_result = _live_call(lambda: reevaluation_agent.analyze(
                            new_information, st.session_state.profile, st.session_state.get("skill_gap") or {},
                            st.session_state.career_analysis, st.session_state.get("job_analysis") or {},
                            st.session_state.get("alignment") or {}, st.session_state.get("decision") or {},
                            st.session_state.get("market_intelligence") or {}, st.session_state.roadmap
                        ))
                        if reevaluation_result.get("status") != "success":
                            st.error(reevaluation_result.get("message", "Re-evaluation failed.")); all_ok = False
                        else:
                            st.session_state.reevaluation = reevaluation_result["reevaluation"]
                if all_ok:
                    progress.progress(1.0)
                    status.success("Complete workflow finished successfully.")
                    st.balloons()
    st.divider()
    st.subheader("Workflow Results")
    result_cols = st.columns(2)
    result_keys = [
        ("Profile", "profile"), ("Career paths", "career_analysis"),
        ("Target job", "job_analysis"), ("Skill gap", "skill_gap"),
        ("Alignment", "alignment"), ("Market intelligence", "market_intelligence"),
        ("Decision", "decision"), ("Roadmap", "roadmap"),
        ("Simulation", "simulation"), ("Re-evaluation", "reevaluation")
    ]
    for i, (label, key) in enumerate(result_keys):
        with result_cols[i % 2]:
            with st.expander(label, expanded=False):
                _render_agent_result(st.session_state.get(key))


# Render the selected execution mode.
if st.session_state.execution_mode == "Guided Workflow":
    if current_stage==1:
        render_stage_1()
    elif current_stage==2:
        render_stage_2()
    elif current_stage==3:
        render_stage_3()
    elif current_stage==4:
        render_stage_4()
    elif current_stage==5:
        render_stage_5()
    elif current_stage==6:
        render_stage_6()
    elif current_stage==7:
        render_stage_7()
    elif current_stage==8:
        render_stage_8()
    elif current_stage==9:
        render_stage_9()
    elif current_stage==10:
        render_stage_10()
elif st.session_state.execution_mode == "Individual Agent":
    render_individual_agent_mode()
else:
    render_complete_workflow_mode()


# =========================================================
# SYSTEM STATUS / RESET / FOOTER
# =========================================================
st.divider()
st.header("📊 Development Status")

status_items = [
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
    current_execution_mode = st.session_state.get("execution_mode", "Guided Workflow")

    for key, value in DEFAULT_STATE.items():

        st.session_state[key] = value

    st.session_state.demo_mode = current_demo_mode
    st.session_state.execution_mode = current_execution_mode
    st.session_state.current_stage = 1

    st.rerun()


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "Powered by Gemini | Agentic AI-Based Autonomous "
    "Career Intelligence and Decision Support System"
)
