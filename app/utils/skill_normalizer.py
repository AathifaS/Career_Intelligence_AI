import re


# ==================================================
# CANONICAL SKILLS
# ==================================================

KNOWN_SKILLS = [
    # Programming languages
    "python",
    "java",
    "c",
    "c++",
    "c#",
    "javascript",
    "typescript",
    "php",
    "ruby",
    "go",
    "rust",
    "kotlin",
    "swift",
    "r",

    # Databases
    "sql",
    "mysql",
    "postgresql",
    "mongodb",
    "oracle",
    "redis",
    "sqlite",

    # AI / ML / Data
    "machine learning",
    "deep learning",
    "artificial intelligence",
    "data science",
    "data analysis",
    "statistics",
    "natural language processing",
    "nlp",
    "computer vision",
    "generative ai",
    "llm",
    "langchain",
    "pandas",
    "numpy",
    "scikit-learn",
    "tensorflow",
    "pytorch",

    # Web development
    "html",
    "css",
    "react",
    "angular",
    "vue",
    "next.js",
    "node.js",
    "express",
    "django",
    "flask",
    "fastapi",
    ".net",
    "asp.net",

    # Cloud
    "aws",
    "azure",
    "google cloud",

    # DevOps
    "docker",
    "kubernetes",
    "jenkins",
    "git",
    "github",
    "gitlab",
    "ci/cd",

    # Analytics / BI
    "power bi",
    "tableau",
    "excel",

    # Other
    "streamlit",
    "api",
    "rest api",
    "graphql",
    "agile",
    "scrum",
]


# ==================================================
# ALIASES
# ==================================================

SKILL_ALIASES = {

    # ----------------------------------------------
    # AI / Machine Learning
    # ----------------------------------------------

    "ml": "machine learning",
    "machine learning": "machine learning",

    "ai": "artificial intelligence",
    "artificial intelligence":
        "artificial intelligence",

    "genai": "generative ai",
    "gen ai": "generative ai",
    "generative ai": "generative ai",

    "llm": "llm",
    "llms": "llm",
    "large language model": "llm",
    "large language models": "llm",

    # ----------------------------------------------
    # Scikit-learn
    # ----------------------------------------------

    "sklearn": "scikit-learn",
    "scikit learn": "scikit-learn",
    "scikit-learn": "scikit-learn",

    # ----------------------------------------------
    # C / C++ / C#
    # ----------------------------------------------

    "cpp": "c++",
    "c++": "c++",

    "csharp": "c#",
    "c sharp": "c#",
    "c#": "c#",

    # ----------------------------------------------
    # JavaScript
    # ----------------------------------------------

    "js": "javascript",
    "javascript": "javascript",

    # ----------------------------------------------
    # TypeScript
    # ----------------------------------------------

    "ts": "typescript",
    "typescript": "typescript",

    # ----------------------------------------------
    # .NET
    # ----------------------------------------------

    "dotnet": ".net",
    ".net": ".net",

    # ----------------------------------------------
    # Node.js
    # ----------------------------------------------

    "node": "node.js",
    "nodejs": "node.js",
    "node js": "node.js",
    "node.js": "node.js",

    # ----------------------------------------------
    # PostgreSQL
    # ----------------------------------------------

    "postgres": "postgresql",
    "postgresql": "postgresql",

    # ----------------------------------------------
    # MongoDB
    # ----------------------------------------------

    "mongo": "mongodb",
    "mongodb": "mongodb",

    # ----------------------------------------------
    # Power BI
    # ----------------------------------------------

    "powerbi": "power bi",
    "power bi": "power bi",

    # ----------------------------------------------
    # Google Cloud
    # ----------------------------------------------

    "gcp": "google cloud",
    "google cloud": "google cloud",

    # ----------------------------------------------
    # NLP
    # ----------------------------------------------

    "nlp": "nlp",
    "natural language processing":
        "natural language processing",

    # ----------------------------------------------
    # Computer Vision
    # ----------------------------------------------

    "cv": "computer vision",
    "computer vision": "computer vision",
}


# ==================================================
# SPECIAL PATTERNS
# ==================================================

SPECIAL_PATTERNS = {

    "c": r"(?<![a-z])c(?![a-z+#])",

    "c++": r"(?<![a-z])c\+\+(?![a-z])",

    "c#": r"(?<![a-z])c#(?![a-z])",

    "r": r"(?<![a-z])r(?![a-z])",

    "ai": r"(?<![a-z])ai(?![a-z])",

    "ml": r"(?<![a-z])ml(?![a-z])",

    "go": r"(?<![a-z])go(?![a-z])",

    "cv": r"(?<![a-z])cv(?![a-z])",

    "js": r"(?<![a-z])js(?![a-z])",

    "ts": r"(?<![a-z])ts(?![a-z])",

    "cpp": r"(?<![a-z])cpp(?![a-z])",

    "csharp": r"(?<![a-z])csharp(?![a-z])",

    "dotnet": r"(?<![a-z])dotnet(?![a-z])",
}


# ==================================================
# CHECK WHETHER A SKILL EXISTS
# ==================================================

def contains_skill(text, skill):

    text = text.lower()
    skill = skill.lower()

    if skill in SPECIAL_PATTERNS:

        pattern = SPECIAL_PATTERNS[skill]

    else:

        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(skill)
            + r"(?![a-z0-9])"
        )

    return re.search(
        pattern,
        text,
        re.IGNORECASE
    ) is not None


# ==================================================
# NORMALIZE ONE SKILL
# ==================================================

def normalize_skill(skill):

    skill = skill.lower().strip()

    return SKILL_ALIASES.get(
        skill,
        skill
    )


# ==================================================
# EXTRACT SKILLS FROM TEXT
# ==================================================

def extract_skills_from_text(text):

    if not text:
        return []

    detected_skills = []

    # ----------------------------------------------
    # Canonical skills
    # ----------------------------------------------

    for skill in KNOWN_SKILLS:

        if contains_skill(text, skill):

            canonical_skill = normalize_skill(
                skill
            )

            if canonical_skill not in detected_skills:

                detected_skills.append(
                    canonical_skill
                )


    # ----------------------------------------------
    # Aliases
    # ----------------------------------------------

    for alias, canonical_skill in SKILL_ALIASES.items():

        if contains_skill(text, alias):

            if canonical_skill not in detected_skills:

                detected_skills.append(
                    canonical_skill
                )


    return detected_skills


# ==================================================
# NORMALIZE A LIST OF SKILLS
# ==================================================

def normalize_skill_list(skills):

    normalized = []

    if not skills:
        return normalized

    for skill in skills:

        canonical_skill = normalize_skill(
            skill
        )

        if canonical_skill not in normalized:

            normalized.append(
                canonical_skill
            )

    return normalized