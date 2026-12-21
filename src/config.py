"""Central configuration, canonical mappings, constants, and paths."""

from pathlib import Path

# Base project directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Data directories
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
SAMPLE_DATA_DIR = DATA_DIR / "sample"

# Output directories
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
CHARTS_DIR = OUTPUTS_DIR / "charts"
REPORTS_DIR = OUTPUTS_DIR / "reports"
EXPORTS_DIR = OUTPUTS_DIR / "exports"

# Media directories
IMAGES_DIR = PROJECT_ROOT / "images"
SCREENSHOTS_DIR = IMAGES_DIR / "screenshots"
GRAPHS_DIR = IMAGES_DIR / "graphs"

# Default filenames
RAW_WIDE_CSV = RAW_DATA_DIR / "poll_responses_raw_wide.csv"
RAW_LONG_CSV = RAW_DATA_DIR / "poll_responses_raw_long.csv"
QUESTION_CATALOG_CSV = RAW_DATA_DIR / "question_catalog.csv"

CLEAN_WIDE_CSV = PROCESSED_DATA_DIR / "poll_responses_clean_wide.csv"
CLEAN_LONG_CSV = PROCESSED_DATA_DIR / "poll_responses_clean_long.csv"
CLEANING_REPORT_JSON = PROCESSED_DATA_DIR / "cleaning_report.json"

GOOGLE_FORMS_SAMPLE_CSV = SAMPLE_DATA_DIR / "google_forms_sample_export.csv"
EXCEL_SAMPLE_XLSX = SAMPLE_DATA_DIR / "survey_sample_excel.xlsx"
QUICK_DEMO_CSV = SAMPLE_DATA_DIR / "quick_demo_poll.csv"
LIVE_POLL_STORE_CSV = SAMPLE_DATA_DIR / "live_poll_store.csv"

# Project metadata
APP_TITLE = "Poll Results Visualizer"
APP_SUBTITLE = "Survey Analytics, Visualization & Insights Platform"
AUTHOR_NAME = "Mohammad Tashfeen"
DEMO_DISPLAY_NAME = "Mohammad Tashfeen"
SURVEY_ID = "POLL-2026-TECH-001"
SURVEY_TITLE = "Student Technology and Learning Tool Preference Survey (Synthetic Demo)"
RANDOM_SEED = 42

# Privacy safeguard: suppress small-group aggregate cells to reduce re-identification risk
MIN_GROUP_SIZE = 5

# Supported file extensions for upload
SUPPORTED_UPLOAD_EXTENSIONS = {".csv", ".xlsx", ".xls"}

# Valid Likert scale labels (1-5)
LIKERT_LABELS = {
    1: "1 — Very dissatisfied",
    2: "2 — Dissatisfied",
    3: "3 — Neutral",
    4: "4 — Satisfied",
    5: "5 — Very satisfied",
}

# Supported question types
QUESTION_TYPES = [
    "single_choice",
    "multiple_select",
    "yes_no",
    "likert",
    "numeric_rating",
    "open_text",
]

QUESTION_TYPE_LABELS = {
    "single_choice": "Single-Choice (MCQ)",
    "multiple_select": "Multiple-Select",
    "yes_no": "Yes / No",
    "likert": "Likert Rating (1–5)",
    "numeric_rating": "Numerical Rating (0–10)",
    "open_text": "Open-Text Feedback",
}

# Canonical option normalization maps (prevents bugs like .str.title() turning "Power BI" into "Power Bi")
TOOL_CANONICAL_MAP = {
    "python": "Python",
    "py": "Python",
    "excel": "Excel",
    "ms excel": "Excel",
    "microsoft excel": "Excel",
    "power bi": "Power BI",
    "powerbi": "Power BI",
    "power-bi": "Power BI",
    "pbi": "Power BI",
    "tableau": "Tableau",
    "tablau": "Tableau",
    "r": "R",
    "r studio": "R",
    "rstudio": "R",
    "sql": "SQL",
}

YES_NO_CANONICAL_MAP = {
    "yes": "Yes",
    "y": "Yes",
    "true": "Yes",
    "1": "Yes",
    "yeah": "Yes",
    "yep": "Yes",
    "no": "No",
    "n": "No",
    "false": "No",
    "0": "No",
    "nope": "No",
}

REGION_CANONICAL_MAP = {
    "north": "North",
    "n": "North",
    "south": "South",
    "s": "South",
    "east": "East",
    "e": "East",
    "west": "West",
    "w": "West",
    "central": "Central",
    "mid": "Central",
}

AGE_GROUP_CANONICAL_MAP = {
    "18-20": "18–20",
    "18–20": "18–20",
    "18 to 20": "18–20",
    "21-24": "21–24",
    "21–24": "21–24",
    "21 to 24": "21–24",
    "25-34": "25–34",
    "25–34": "25–34",
    "25 to 34": "25–34",
    "35+": "35+",
    "35 and above": "35+",
    "35-44": "35+",
}

STUDY_TRACK_CANONICAL_MAP = {
    "data science": "Data Science",
    "ds": "Data Science",
    "business analytics": "Business Analytics",
    "ba": "Business Analytics",
    "computer science": "Computer Science",
    "cs": "Computer Science",
    "commerce & finance": "Commerce & Finance",
    "commerce and finance": "Commerce & Finance",
    "commerce": "Commerce & Finance",
    "finance": "Commerce & Finance",
    "other": "Other",
}

RESOURCE_CANONICAL_MAP = {
    "youtube tutorials": "YouTube Tutorials",
    "youtube": "YouTube Tutorials",
    "interactive notebooks": "Interactive Notebooks",
    "notebooks": "Interactive Notebooks",
    "jupyter notebooks": "Interactive Notebooks",
    "official documentation": "Official Documentation",
    "documentation": "Official Documentation",
    "docs": "Official Documentation",
    "online courses": "Online Courses",
    "courses": "Online Courses",
    "study groups": "Study Groups",
    "peer groups": "Study Groups",
    "practice projects": "Practice Projects",
    "projects": "Practice Projects",
}

# Common column aliases for automatic mapping during CSV / Excel / Google Forms imports
COLUMN_ALIASES = {
    "respondent_id": [
        "respondent_id", "respondent id", "response_id", "response id", "id", "user_id",
        "participant_id", "anonymous_id", "record_id",
    ],
    "timestamp": [
        "timestamp", "date", "submission date", "submitted_at", "response_date",
        "created_at", "time", "datetime", "submission_time",
    ],
    "age_group": [
        "age_group", "age group", "age", "age_bracket", "age range", "your age group",
    ],
    "region": [
        "region", "location", "zone", "area", "city", "state", "geography", "your region",
    ],
    "study_track": [
        "study_track", "study track", "department", "track", "field", "major", "background",
        "academic track", "role", "group",
    ],
    "preferred_tool": [
        "preferred_tool", "preferred tool", "selected option", "answer", "tool", "favorite tool",
        "favourite tool", "choice", "option", "which tool do you prefer",
        "which primary analytics or learning tool do you prefer?",
    ],
    "learning_resources": [
        "learning_resources", "learning resources", "resources", "additional resources",
        "which additional learning resources do you use regularly? (select all that apply)",
        "select all", "tools used",
    ],
    "overall_satisfied": [
        "overall_satisfied", "overall satisfied", "satisfied", "yes_no", "would continue",
        "are you satisfied with your selected primary tool overall?",
        "are you satisfied with the selected service?",
    ],
    "satisfaction_rating": [
        "satisfaction_rating", "satisfaction rating", "satisfaction", "rating", "score",
        "satisfaction (1-5)", "satisfaction (1–5)", "likert",
        "how satisfied are you with the learning resources available for your preferred tool?",
        "how satisfied are you?",
    ],
    "recommendation_score": [
        "recommendation_score", "recommendation score", "nps", "recommend", "recommend (0-10)",
        "how likely are you to recommend this tool to a fellow student? (0–10)",
        "how likely are you to recommend this tool to a fellow student? (0-10)",
    ],
    "feedback_text": [
        "feedback_text", "feedback text", "feedback", "comment", "comments", "response",
        "suggestions", "open feedback", "improvement",
        "what improvement would you suggest for your preferred tool or learning resources?",
        "what improvement would you suggest?",
    ],
}

# Domain-tuned color palette (consistent across Plotly & Matplotlib)
PALETTE_PRIMARY = "#3730A3"      # Deep Indigo
PALETTE_SECONDARY = "#0EA5E9"    # Sky Blue
PALETTE_ACCENT = "#10B981"       # Emerald
PALETTE_WARNING = "#F59E0B"      # Amber
PALETTE_DANGER = "#EF4444"       # Coral Red
PALETTE_SLATE = "#475569"        # Slate
PALETTE_LIGHT_BG = "#F8FAFC"     # Soft Canvas
PALETTE_BORDER = "#E2E8F0"       # Subtle Border

TOOL_COLORS = {
    "Python": "#3730A3",
    "Excel": "#10B981",
    "Power BI": "#F59E0B",
    "Tableau": "#0EA5E9",
    "R": "#8B5CF6",
}

CATEGORICAL_COLORS = [
    "#3730A3", "#0EA5E9", "#10B981", "#F59E0B", "#8B5CF6", "#EC4899", "#14B8A6", "#64748B"
]

YES_NO_COLORS = {
    "Yes": "#10B981",
    "No": "#EF4444",
}

LIKERT_COLORS = ["#EF4444", "#F97316", "#F59E0B", "#22C55E", "#15803D"]

# Curated English stopwords for offline open-text analysis (no internet download needed!)
STOPWORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any",
    "are", "aren't", "as", "at", "be", "because", "been", "before", "being", "below",
    "between", "both", "but", "by", "can", "can't", "cannot", "could", "did", "didn't",
    "do", "does", "doesn't", "doing", "don't", "down", "during", "each", "few", "for",
    "from", "further", "had", "has", "hasn't", "have", "haven't", "having", "he", "her",
    "here", "hers", "herself", "him", "himself", "his", "how", "i", "if", "in", "into",
    "is", "isn't", "it", "it's", "its", "itself", "just", "me", "more", "most", "must",
    "my", "myself", "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other",
    "our", "ours", "ourselves", "out", "over", "own", "really", "same", "she", "should",
    "so", "some", "such", "than", "that", "the", "their", "theirs", "them", "themselves",
    "then", "there", "these", "they", "this", "those", "through", "to", "too", "under",
    "until", "up", "very", "was", "wasn't", "we", "were", "weren't", "what", "when",
    "where", "which", "while", "who", "whom", "why", "will", "with", "would", "you",
    "your", "yours", "yourself", "yourselves", "also", "get", "much", "like", "make",
    "makes", "need", "needs", "still", "even", "lot", "using", "used", "use", "tool",
    "tools", "nan", "none", "null", "n/a", "na", "could", "would", "one", "two", "well",
    "way", "thing", "things", "bit", "quite", "pretty", "always", "often",
}

# Transparent rule-based sentiment lexicon (explicitly labeled as heuristic / model-derived)
POSITIVE_WORDS = {
    "great", "excellent", "helpful", "useful", "love", "loved", "easy", "intuitive",
    "smooth", "fast", "clear", "amazing", "best", "good", "awesome", "clean", "reliable",
    "flexible", "powerful", "practical", "friendly", "interactive", "strong", "effective",
    "versatile", "enjoy", "enjoyable", "super", "fantastic", "solid", "modern", "impressive",
    "well", "valuable", "simple", "organized", "satisfied", "recommend", "wonderful",
}

NEGATIVE_WORDS = {
    "slow", "confusing", "difficult", "hard", "complex", "buggy", "crash", "crashes",
    "crashing", "poor", "bad", "worse", "worst", "expensive", "pricey", "laggy", "lag",
    "clunky", "outdated", "limited", "frustrating", "annoying", "steep", "error", "errors",
    "broken", "missing", "unclear", "weak", "heavy", "complicated", "lack", "lacks",
    "lacking", "struggle", "struggling", "freeze", "freezes", "dissatisfied", "issue",
    "issues", "problem", "problems", "overwhelming", "boring", "unintuitive",
}

NEGATION_WORDS = {"not", "no", "never", "hardly", "without", "dont", "don't", "isn't", "isnt", "wasn't", "wasnt"}
