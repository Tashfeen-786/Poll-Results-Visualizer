"""Page 11 — Project Information, Architecture, Methodology & Author Credit."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.ui_components import render_hero, render_note, render_section_title
from src.config import AUTHOR_NAME, RANDOM_SEED, SURVEY_TITLE


def render_project_info() -> None:
    render_hero(
        badge="DOCUMENTATION & METHODOLOGY",
        title="About Poll Results Visualizer",
        subtitle="Complete end-to-end Data Science survey analytics application built with Python, Pandas, NumPy, Matplotlib, Seaborn, Plotly, WordCloud, SciPy, OpenPyXL, Pytest, and Streamlit.",
    )

    c1, c2 = st.columns(2)
    with c1:
        render_section_title("Project Objective")
        st.write(
            "Poll Results Visualizer transforms raw survey or poll responses into clean datasets, "
            "accurate option-wise percentages, statistical summaries, interactive visualizations, "
            "word clouds, and transparent rule-based insights — helping stakeholders make data-backed decisions."
        )
        render_section_title("Three Explanations")
        with st.expander("Beginner-Friendly Explanation", expanded=True):
            st.write(
                "This app takes messy survey spreadsheets, removes duplicates and typos, counts votes fairly, "
                "draws easy-to-read charts and word clouds, and highlights the biggest takeaways automatically."
            )
        with st.expander("Technical Data Science Explanation"):
            st.write(
                "Implements a modular ETL-to-analytics pipeline supporting six survey question types via canonical "
                "option normalization, denominator-aware aggregation, Wilson score binomial CIs, Chi-square & "
                "Kruskal-Wallis hypothesis tests with assumption checks, offline stopword/lexicon text analysis, "
                "and privacy-preserving small-group suppression (n < 5)."
            )
        with st.expander("Industry-Oriented Explanation"):
            st.write(
                "Mirrors the analytical workflow used across market research, HR engagement, education course "
                "evaluations, healthcare patient satisfaction, civic opinion tracking, and media polls — running "
                "completely offline on standard CPU hardware."
            )

    with c2:
        render_section_title("End-to-End Architecture")
        st.code(
            """Poll Data Input (Synthetic / CSV / Excel / Google Forms)
        │
        ▼
File & Schema Validation (Extensions, Encoding, Range Audit)
        │
        ▼
Data Cleaning & Preprocessing (Dedup, Canonical Map, NaN-safe)
        │
        ▼
Reusable Multi-Question Analysis Engine
 (MCQ | Multi-Select | Yes/No | Likert | Numeric | Open-Text)
        │
        ├──► Statistical Tests (Wilson CI, Chi-Square, Kruskal-Wallis)
        ├──► Text Analysis (Stopwords, Bigrams, WordCloud, Lexicon)
        └──► Rule-Based Insights Engine (Finding → Rec.)
        │
        ▼
Interactive Streamlit Dashboard + Static PNG Charts + Reports
        │
        ▼
Decision Support (Excel / Markdown / HTML / CSV Exports)""",
            language="text",
        )

    render_section_title("Technology Stack Selection (Option B — Preferred Intermediate)")
    stack_df = pd.DataFrame(
        [
            {"Option": "A — Beginner", "Libraries": "Python, Pandas, NumPy, Matplotlib, Jupyter", "Dashboard": "No", "Complexity": "Low", "Selected": "No"},
            {"Option": "B — Intermediate", "Libraries": "Python 3.12+, Pandas, NumPy, Matplotlib, Seaborn, Plotly, WordCloud, Streamlit, OpenPyXL, SciPy, Scikit-learn, Pytest", "Dashboard": "Yes (12 views)", "Complexity": "Moderate (CPU-only)", "Selected": "YES (Preferred)"},
            {"Option": "C — Advanced", "Libraries": "Transformers NLP, FastAPI, Databases, Cloud Ops", "Dashboard": "Yes", "Complexity": "High (GPU/Infra)", "Selected": "No (Overkill for local student demo)"},
        ]
    )
    st.dataframe(stack_df, use_container_width=True, hide_index=True)

    render_section_title("Dataset & Privacy Safeguards")
    st.markdown(
        f"""
- **Default Dataset:** *{SURVEY_TITLE}* (`600` unique synthetic respondents + `18` injected duplicate rows in raw dataset for preprocessing proof; fixed random seed = `{RANDOM_SEED}`).
- **Supported Question Types:** Single-choice, Multiple-select (explicit respondent denominator), Yes/No, Likert (1–5), Numerical rating (0–10), and Open-text feedback.
- **Privacy Design:** Zero names, email addresses, or phone numbers collected. Anonymous IDs only (`RESP-0001`). Aggregate group cells with `n < 5` are suppressed to reduce re-identification risk.
- **No Unverified Claims:** This project is an independent student/portfolio application. It has no affiliation, partnership, or integration with Google, SurveyMonkey, Qualtrics, YouGov, Pew Research, or Nielsen.
- **Limitations:** Synthetic data illustrates workflow correctness only and does NOT represent real public opinion or election forecasts. Lexicon sentiment labels are heuristic estimates, not verified human opinions. Correlation never proves causation.
"""
    )

    render_note(f"Author & Copyright: Developed by {AUTHOR_NAME} — Copyright (c) 2026 {AUTHOR_NAME}. All Rights Reserved.")
