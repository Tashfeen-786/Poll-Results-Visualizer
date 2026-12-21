"""Reproducible synthetic poll & survey dataset generator.

Generates a clearly labeled synthetic dataset:
  "Student Technology and Learning Tool Preference Survey (Synthetic Demo)"

Includes:
  - 600 unique anonymous respondents (RESP-0001 to RESP-0600)
  - 6 questions spanning all supported question types:
      Q1: single_choice (Preferred primary tool)
      Q2: multiple_select (Additional learning resources used)
      Q3: yes_no (Overall satisfaction with selected tool)
      Q4: likert (1-5 satisfaction with learning resources)
      Q5: numeric_rating (0-10 recommendation likelihood)
      Q6: open_text (Suggested improvements)
  - Non-uniform, realistic demographic & regional distributions
  - Controlled raw-data imperfections (duplicates, casing/whitespace,
    invalid ratings, invalid timestamps, missing critical & optional values)
  - Google Forms CSV export sample, Excel sample workbook, quick demo CSV

No real names, email addresses, phone numbers, or sensitive PII are generated.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
from typing import Tuple

import numpy as np
import pandas as pd

from src.config import (
    EXCEL_SAMPLE_XLSX,
    GOOGLE_FORMS_SAMPLE_CSV,
    PROCESSED_DATA_DIR,
    QUESTION_CATALOG_CSV,
    QUICK_DEMO_CSV,
    RANDOM_SEED,
    RAW_DATA_DIR,
    RAW_LONG_CSV,
    RAW_WIDE_CSV,
    SAMPLE_DATA_DIR,
    SURVEY_ID,
)

# Survey question definitions (catalog metadata)
QUESTION_CATALOG = [
    {
        "poll_id": SURVEY_ID,
        "question_id": "Q1",
        "question_column": "preferred_tool",
        "question_text": "Which primary analytics or learning tool do you prefer?",
        "question_type": "single_choice",
        "allowed_options": "Python|Excel|Power BI|Tableau|R",
        "scale_min": np.nan,
        "scale_max": np.nan,
        "required": True,
    },
    {
        "poll_id": SURVEY_ID,
        "question_id": "Q2",
        "question_column": "learning_resources",
        "question_text": "Which additional learning resources do you use regularly? (Select all that apply)",
        "question_type": "multiple_select",
        "allowed_options": "YouTube Tutorials|Interactive Notebooks|Official Documentation|Online Courses|Study Groups|Practice Projects",
        "scale_min": np.nan,
        "scale_max": np.nan,
        "required": False,
    },
    {
        "poll_id": SURVEY_ID,
        "question_id": "Q3",
        "question_column": "overall_satisfied",
        "question_text": "Are you satisfied with your selected primary tool overall?",
        "question_type": "yes_no",
        "allowed_options": "Yes|No",
        "scale_min": np.nan,
        "scale_max": np.nan,
        "required": True,
    },
    {
        "poll_id": SURVEY_ID,
        "question_id": "Q4",
        "question_column": "satisfaction_rating",
        "question_text": "How satisfied are you with the learning resources available for your preferred tool?",
        "question_type": "likert",
        "allowed_options": "1|2|3|4|5",
        "scale_min": 1,
        "scale_max": 5,
        "required": True,
    },
    {
        "poll_id": SURVEY_ID,
        "question_id": "Q5",
        "question_column": "recommendation_score",
        "question_text": "How likely are you to recommend this tool to a fellow student? (0–10)",
        "question_type": "numeric_rating",
        "allowed_options": "0|1|2|3|4|5|6|7|8|9|10",
        "scale_min": 0,
        "scale_max": 10,
        "required": False,
    },
    {
        "poll_id": SURVEY_ID,
        "question_id": "Q6",
        "question_column": "feedback_text",
        "question_text": "What improvement would you suggest for your preferred tool or learning resources?",
        "question_type": "open_text",
        "allowed_options": "",
        "scale_min": np.nan,
        "scale_max": np.nan,
        "required": False,
    },
]

# Realistic comment templates conditioned on satisfaction band
POSITIVE_COMMENTS = {
    "Python": [
        "Great flexibility and huge community tutorials, would love more beginner visualization projects.",
        "Very useful for data cleaning and automation. Interactive notebooks make learning smooth and clear.",
        "Excellent library ecosystem and clear documentation. More real-world datasets would make practice even better.",
        "Love using Python for statistics and charts. Faster setup guides for beginners would be helpful.",
        "Awesome tool for portfolio projects! Organized video walkthroughs on Pandas and Plotly would help.",
        "Super versatile and powerful. Adding more guided exercises on dashboard deployment would be valuable.",
    ],
    "Excel": [
        "Easy to start and very intuitive for quick summaries and pivot tables. More dashboard templates would help.",
        "Helpful for business reporting and fast calculations. Better examples on Power Query would be great.",
        "Smooth experience for everyday analysis. Would appreciate clearer tutorials on dynamic arrays.",
        "Simple, clean, and reliable for class assignments. More automation examples would be awesome.",
        "Very practical for spreadsheets and tables. Interactive practice datasets would make it even stronger.",
    ],
    "Power BI": [
        "Great interactive dashboards and clear visuals. More step-by-step DAX practice exercises would be helpful.",
        "Excellent for storytelling with charts. Beginner-friendly guides on data modeling would improve learning.",
        "Love how fast reports come together. Would appreciate more sample datasets for portfolio practice.",
        "Strong visual capabilities and clean layouts. Clearer troubleshooting tips for refreshing data would help.",
        "Very useful for business analytics presentations. More community templates would be fantastic.",
    ],
    "Tableau": [
        "Amazing visual storytelling and intuitive drag-and-drop charts. More free student datasets would help.",
        "Clean and impressive dashboard designs. Clearer guides on calculated fields would make it even better.",
        "Really enjoy creating interactive charts quickly. Better documentation for publishing workflows would help.",
        "Smooth learning curve for basic charts. Would love more hands-on workshops and practice projects.",
    ],
    "R": [
        "Excellent for statistical analysis and clean ggplot2 visualizations. More beginner case studies would help.",
        "Great reproducibility with notebooks and strong packages. Faster onboarding tutorials would be useful.",
        "Very reliable for academic research and hypothesis testing. Clearer examples on data wrangling would help.",
        "Solid statistical capabilities and well-organized documentation. More interactive dashboard examples would help.",
    ],
}

NEUTRAL_COMMENTS = {
    "Python": [
        "Good overall, though installation and virtual environment errors can be confusing for beginners.",
        "Useful once learned, but debugging package conflicts takes time. Needs simpler setup tutorials.",
        "Works well for projects, however documentation feels overwhelming without guided examples.",
        "Decent experience overall. Better structured beginner playlists would save a lot of study time.",
    ],
    "Excel": [
        "Works fine for small files, but gets slow with large datasets. Needs better performance tips.",
        "Good for basics, though creating modern interactive dashboards feels limited compared to BI tools.",
        "Familiar interface, but formula errors are sometimes hard to trace. More troubleshooting examples needed.",
        "Helpful for simple tables; adding clearer automation tutorials would improve daily workflow.",
    ],
    "Power BI": [
        "Useful for charts, though DAX formulas can be confusing at first. Needs clearer beginner explanations.",
        "Good visual output, but the interface feels heavy on older laptops. Lightweight practice files would help.",
        "Decent reporting features, yet macOS limitations create issues for some students in study groups.",
        "Satisfactory overall; needs more structured documentation for data transformation steps.",
    ],
    "Tableau": [
        "Nice charts, though licensing costs feel expensive after student trials expire.",
        "Good visual options, but calculated fields require clearer step-by-step tutorials.",
        "Decent dashboard workflow, yet sharing options feel limited without paid plans.",
        "Average experience with larger extracts; performance tuning guides would help.",
    ],
    "R": [
        "Strong for statistics, but syntax feels confusing when switching between base R and tidyverse.",
        "Good academic support, though fewer beginner job-focused tutorials exist compared to Python.",
        "Helpful for reports, yet package installation issues occasionally slow down lab sessions.",
    ],
}

NEGATIVE_COMMENTS = {
    "Python": [
        "Installation issues and confusing error messages make the early learning curve frustrating and hard.",
        "Package conflicts kept crashing my notebook environment. Needs much clearer troubleshooting documentation.",
        "Too complex for quick classroom charts without spending hours reading unclear documentation.",
        "Struggling with environment setup and missing beginner examples. Very overwhelming at the start.",
    ],
    "Excel": [
        "Very slow and freezes when opening large survey CSV files. Missing proper reproducibility features.",
        "Hard to track formula changes across sheets; errors are frustrating and easy to miss.",
        "Limited charting flexibility and clunky workflow for repeating monthly survey reports.",
        "Outdated feel for advanced statistical testing and poor handling of messy text data.",
    ],
    "Power BI": [
        "DAX syntax is confusing and poorly explained. Interface feels laggy and crashes on 4 GB laptops.",
        "Missing native support for non-Windows devices creates major issues for student collaboration.",
        "Difficult data modeling setup and unclear error messages when importing Excel sheets.",
    ],
    "Tableau": [
        "Too expensive beyond the free trial and limited local saving options are frustrating.",
        "Complex calculated fields and unclear error messages slowed down our project deadline.",
        "Heavy memory usage and slow dashboard loading make practice difficult on basic laptops.",
    ],
    "R": [
        "Steep learning curve with confusing error messages and limited beginner video tutorials.",
        "Hard to configure on Windows laptops and inconsistent package updates cause annoying crashes.",
        "Outdated interface feel in some packages and lacking clear industry dashboard guides.",
    ],
}


def build_question_catalog() -> pd.DataFrame:
    """Return the survey question metadata catalog as a DataFrame."""
    return pd.DataFrame(QUESTION_CATALOG)


def _generate_clean_base_df(n_respondents: int = 600, seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Generate clean, realistic synthetic wide-format responses prior to injecting imperfections."""
    rng = np.random.default_rng(seed)

    regions = ["North", "South", "East", "West", "Central"]
    region_probs = [0.28, 0.24, 0.16, 0.20, 0.12]

    age_groups = ["18–20", "21–24", "25–34", "35+"]
    age_probs = [0.26, 0.44, 0.22, 0.08]

    tracks = [
        "Data Science",
        "Business Analytics",
        "Computer Science",
        "Commerce & Finance",
        "Other",
    ]
    track_probs = [0.29, 0.23, 0.21, 0.17, 0.10]

    tools = ["Python", "Excel", "Power BI", "Tableau", "R"]
    # Track-conditional tool preferences for realistic comparative analysis
    tool_probs_by_track = {
        "Data Science": [0.58, 0.08, 0.10, 0.09, 0.15],
        "Business Analytics": [0.24, 0.28, 0.28, 0.16, 0.04],
        "Computer Science": [0.62, 0.09, 0.12, 0.10, 0.07],
        "Commerce & Finance": [0.09, 0.50, 0.25, 0.13, 0.03],
        "Other": [0.26, 0.34, 0.17, 0.14, 0.09],
    }
    # Subtle regional tilt modifiers
    region_tilt = {
        "North": np.array([1.15, 0.95, 1.05, 0.90, 0.85]),
        "South": np.array([1.22, 0.88, 1.00, 1.05, 1.05]),
        "East": np.array([0.92, 1.15, 1.02, 0.88, 1.10]),
        "West": np.array([1.05, 0.88, 1.15, 1.25, 0.82]),
        "Central": np.array([0.85, 1.28, 1.05, 0.82, 0.90]),
    }

    resources = [
        "YouTube Tutorials",
        "Interactive Notebooks",
        "Official Documentation",
        "Online Courses",
        "Study Groups",
        "Practice Projects",
    ]
    base_res_probs = {
        "Python": [0.68, 0.62, 0.45, 0.54, 0.26, 0.58],
        "Excel": [0.72, 0.12, 0.25, 0.50, 0.34, 0.42],
        "Power BI": [0.66, 0.18, 0.38, 0.56, 0.29, 0.48],
        "Tableau": [0.62, 0.15, 0.40, 0.52, 0.24, 0.45],
        "R": [0.48, 0.54, 0.56, 0.44, 0.32, 0.46],
    }

    # Likert satisfaction distributions per tool (1..5)
    likert_probs_by_tool = {
        "Python": [0.03, 0.06, 0.16, 0.39, 0.36],
        "Excel": [0.05, 0.10, 0.24, 0.37, 0.24],
        "Power BI": [0.04, 0.09, 0.22, 0.38, 0.27],
        "Tableau": [0.06, 0.13, 0.23, 0.35, 0.23],
        "R": [0.05, 0.11, 0.25, 0.36, 0.23],
    }
    region_rating_shift = {
        "North": 0.1,
        "South": 0.25,
        "East": -0.1,
        "West": 0.15,
        "Central": -0.15,
    }

    # Build 90-day submission window with realistic campaign waves
    start_dt = datetime(2026, 9, 15, 8, 0, 0)
    day_offsets = np.arange(90)
    wave_weights = (
        1.0
        + 0.7 * np.exp(-((day_offsets - 10) ** 2) / 28.0)   # Launch wave
        + 0.9 * np.exp(-((day_offsets - 42) ** 2) / 36.0)   # Mid-term survey push
        + 1.15 * np.exp(-((day_offsets - 76) ** 2) / 30.0)  # Final reminder wave
    )
    # Slightly fewer submissions on weekends
    for i, d in enumerate(day_offsets):
        dow = (start_dt + timedelta(days=int(d))).weekday()
        if dow >= 5:
            wave_weights[i] *= 0.62
    wave_weights /= wave_weights.sum()

    rows = []
    for i in range(1, n_respondents + 1):
        resp_id = f"RESP-{i:04d}"
        day = int(rng.choice(day_offsets, p=wave_weights))
        hour = int(rng.choice(np.arange(8, 23)))
        minute = int(rng.integers(0, 60))
        second = int(rng.integers(0, 60))
        ts = start_dt + timedelta(days=day, hours=hour, minutes=minute, seconds=second)

        region = str(rng.choice(regions, p=region_probs))
        age_group = str(rng.choice(age_groups, p=age_probs))
        track = str(rng.choice(tracks, p=track_probs))

        p_tool = np.array(tool_probs_by_track[track]) * region_tilt[region]
        p_tool /= p_tool.sum()
        tool = str(rng.choice(tools, p=p_tool))

        # Multiple select: pick resources based on probabilities, ensure 1..4 chosen
        chosen = [r for r, prob in zip(resources, base_res_probs[tool]) if rng.random() < prob]
        if not chosen:
            chosen = [str(rng.choice(resources))]
        if len(chosen) > 4:
            chosen = list(rng.choice(chosen, size=4, replace=False))
        # Preserve consistent catalog order for readability
        chosen = [r for r in resources if r in chosen]
        resources_str = "|".join(chosen)

        # Satisfaction rating (1-5) with slight regional shift
        base_likert = int(rng.choice([1, 2, 3, 4, 5], p=likert_probs_by_tool[tool]))
        shift_draw = rng.random()
        if region_rating_shift[region] > 0 and shift_draw < region_rating_shift[region]:
            base_likert = min(5, base_likert + 1)
        elif region_rating_shift[region] < 0 and shift_draw < abs(region_rating_shift[region]):
            base_likert = max(1, base_likert - 1)

        # Yes/No overall satisfaction aligned with Likert rating
        yes_prob_map = {1: 0.12, 2: 0.28, 3: 0.62, 4: 0.89, 5: 0.96}
        overall_sat = "Yes" if rng.random() < yes_prob_map[base_likert] else "No"

        # Numerical recommendation score (0-10) correlated with Likert rating
        expected_rec = 1.85 * base_likert - 0.15
        rec_score = int(np.clip(np.round(rng.normal(expected_rec, 1.25)), 0, 10))

        # Open-text feedback (~14% intentionally blank as optional field)
        if rng.random() < 0.14:
            feedback = ""
        elif base_likert >= 4:
            feedback = str(rng.choice(POSITIVE_COMMENTS[tool]))
        elif base_likert == 3:
            feedback = str(rng.choice(NEUTRAL_COMMENTS[tool]))
        else:
            feedback = str(rng.choice(NEGATIVE_COMMENTS[tool]))

        rows.append(
            {
                "poll_id": SURVEY_ID,
                "respondent_id": resp_id,
                "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "age_group": age_group,
                "region": region,
                "study_track": track,
                "preferred_tool": tool,
                "learning_resources": resources_str,
                "overall_satisfied": overall_sat,
                "satisfaction_rating": base_likert,
                "recommendation_score": rec_score,
                "feedback_text": feedback,
            }
        )

    return pd.DataFrame(rows)


def _inject_controlled_imperfections(df_clean: pd.DataFrame, seed: int = RANDOM_SEED + 100) -> pd.DataFrame:
    """Inject controlled realistic raw-data defects to demonstrate preprocessing."""
    rng = np.random.default_rng(seed)
    df = df_clean.copy().astype(object)

    # 1. Casing / whitespace / alias inconsistencies in preferred_tool
    tool_variants = {
        "Python": ["python", " Python ", "PYTHON", "  python  "],
        "Excel": ["excel", " Excel ", "EXCEL", "MS Excel"],
        "Power BI": ["power bi", "PowerBi", "power-bi", " Power BI "],
        "Tableau": ["tableau", " Tableau ", "TABLEAU"],
        "R": ["r", " R ", "rstudio"],
    }
    tool_idx = rng.choice(df.index, size=48, replace=False)
    for idx in tool_idx:
        val = str(df.at[idx, "preferred_tool"])
        if val in tool_variants:
            df.at[idx, "preferred_tool"] = str(rng.choice(tool_variants[val]))

    # 2. Casing / whitespace variations in region and overall_satisfied
    reg_idx = rng.choice(df.index, size=24, replace=False)
    for idx in reg_idx:
        val = str(df.at[idx, "region"])
        df.at[idx, "region"] = str(rng.choice([val.lower(), f" {val} ", val.upper()]))

    yn_idx = rng.choice(df.index, size=26, replace=False)
    for idx in yn_idx:
        val = str(df.at[idx, "overall_satisfied"])
        if val == "Yes":
            df.at[idx, "overall_satisfied"] = str(rng.choice(["yes", "YES ", "y", " Yes"]))
        else:
            df.at[idx, "overall_satisfied"] = str(rng.choice(["no", "NO ", "n", " No"]))

    # 3. Missing critical values (small number, preserved for remaining valid questions!)
    miss_tool_idx = rng.choice(df.index, size=6, replace=False)
    df.loc[miss_tool_idx, "preferred_tool"] = np.nan

    miss_yn_idx = rng.choice(df.index, size=8, replace=False)
    df.loc[miss_yn_idx, "overall_satisfied"] = np.nan

    miss_likert_idx = rng.choice(df.index, size=7, replace=False)
    df.loc[miss_likert_idx, "satisfaction_rating"] = np.nan

    miss_rec_idx = rng.choice(df.index, size=14, replace=False)
    df.loc[miss_rec_idx, "recommendation_score"] = np.nan

    # 4. Invalid out-of-range or non-numeric ratings
    invalid_likert_pool = [i for i in df.index if i not in miss_likert_idx]
    inv_l_idx = rng.choice(invalid_likert_pool, size=8, replace=False)
    inv_l_vals = [0, 6, 99, -2, "four", "N/A", 7, 10]
    for idx, bad_val in zip(inv_l_idx, inv_l_vals):
        df.at[idx, "satisfaction_rating"] = bad_val

    invalid_rec_pool = [i for i in df.index if i not in miss_rec_idx]
    inv_r_idx = rng.choice(invalid_rec_pool, size=6, replace=False)
    inv_r_vals = [-1, 11, 15, "ten", "high", 20]
    for idx, bad_val in zip(inv_r_idx, inv_r_vals):
        df.at[idx, "recommendation_score"] = bad_val

    # 5. A few invalid timestamps
    inv_ts_idx = rng.choice(df.index, size=4, replace=False)
    inv_ts_vals = ["invalid-date", "2026-13-45", "", "TBD"]
    for idx, bad_ts in zip(inv_ts_idx, inv_ts_vals):
        df.at[idx, "timestamp"] = bad_ts

    # 6. Extra whitespace & weird punctuation in feedback text
    non_empty_fb = df.index[df["feedback_text"].astype(str).str.len() > 5].tolist()
    messy_fb_idx = rng.choice(non_empty_fb, size=18, replace=False)
    for idx in messy_fb_idx:
        df.at[idx, "feedback_text"] = f"   {df.at[idx, 'feedback_text']}   "

    # 7. Inject 18 duplicate submission rows
    dup_rows = df.sample(n=18, random_state=seed).copy()
    df_dirty = pd.concat([df, dup_rows], ignore_index=True)

    # Shuffle reproducibly while keeping realistic order
    df_dirty = df_dirty.sort_values(
        by="respondent_id", kind="mergesort"
    ).reset_index(drop=True)
    return df_dirty


def wide_to_long(df_wide: pd.DataFrame, catalog_df: pd.DataFrame) -> pd.DataFrame:
    """Convert wide-format survey responses into normalized long-format table."""
    meta_cols = ["poll_id", "respondent_id", "timestamp", "age_group", "region", "study_track"]
    existing_meta = [c for c in meta_cols if c in df_wide.columns]

    long_records = []
    for _, q in catalog_df.iterrows():
        qcol = q["question_column"]
        if qcol not in df_wide.columns:
            continue
        qtype = q["question_type"]
        for row_idx, row in df_wide.iterrows():
            val = row[qcol]
            rec = {m: row[m] for m in existing_meta}
            rec["response_id"] = f"{row['respondent_id']}-{q['question_id']}-{row_idx}"
            rec["question_id"] = q["question_id"]
            rec["question_text"] = q["question_text"]
            rec["question_type"] = qtype
            rec["selected_option"] = val if qtype in ("single_choice", "multiple_select", "yes_no") else np.nan
            rec["numeric_rating"] = val if qtype in ("likert", "numeric_rating") else np.nan
            rec["feedback_text"] = val if qtype == "open_text" else np.nan
            long_records.append(rec)

    return pd.DataFrame(long_records)


def _create_google_forms_sample(df_clean: pd.DataFrame) -> pd.DataFrame:
    """Create a realistic Google Forms CSV export sample (timestamp + full question headers)."""
    sample = df_clean.sample(n=120, random_state=RANDOM_SEED + 7).copy()
    gf_df = pd.DataFrame(
        {
            "Timestamp": pd.to_datetime(sample["timestamp"]).dt.strftime("%m/%d/%Y %H:%M:%S"),
            "Your Age Group": sample["age_group"],
            "Your Region": sample["region"],
            "Academic Track": sample["study_track"],
            "Which primary analytics or learning tool do you prefer?": sample["preferred_tool"],
            "Which additional learning resources do you use regularly? (Select all that apply)": sample["learning_resources"].str.replace("|", ", ", regex=False),
            "Are you satisfied with your selected primary tool overall?": sample["overall_satisfied"],
            "How satisfied are you with the learning resources available for your preferred tool?": sample["satisfaction_rating"],
            "How likely are you to recommend this tool to a fellow student? (0–10)": sample["recommendation_score"],
            "What improvement would you suggest for your preferred tool or learning resources?": sample["feedback_text"],
        }
    )
    return gf_df.reset_index(drop=True)


def generate_all_datasets(n_respondents: int = 600, seed: int = RANDOM_SEED) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Generate and persist all raw & sample survey datasets."""
    for directory in (RAW_DATA_DIR, PROCESSED_DATA_DIR, SAMPLE_DATA_DIR):
        directory.mkdir(parents=True, exist_ok=True)

    catalog_df = build_question_catalog()
    clean_base_df = _generate_clean_base_df(n_respondents=n_respondents, seed=seed)
    raw_wide_df = _inject_controlled_imperfections(clean_base_df, seed=seed + 100)
    raw_long_df = wide_to_long(raw_wide_df, catalog_df)

    # Save raw datasets
    catalog_df.to_csv(QUESTION_CATALOG_CSV, index=False)
    raw_wide_df.to_csv(RAW_WIDE_CSV, index=False)
    raw_long_df.to_csv(RAW_LONG_CSV, index=False)

    # Save sample importable datasets
    gf_df = _create_google_forms_sample(clean_base_df)
    gf_df.to_csv(GOOGLE_FORMS_SAMPLE_CSV, index=False)

    # Excel multi-sheet sample workbook
    with pd.ExcelWriter(EXCEL_SAMPLE_XLSX, engine="openpyxl") as writer:
        clean_base_df.head(200).to_excel(writer, sheet_name="Survey_Responses", index=False)
        catalog_df.to_excel(writer, sheet_name="Question_Catalog", index=False)

    # Quick demo CSV (40 rows, slightly messy for import preview testing)
    quick_df = raw_wide_df.head(40).copy()
    quick_df.to_csv(QUICK_DEMO_CSV, index=False)

    return raw_wide_df, raw_long_df, catalog_df


if __name__ == "__main__":
    rw, rl, cat = generate_all_datasets()
    print(f"Generated raw wide: {rw.shape} -> {RAW_WIDE_CSV}")
    print(f"Generated raw long: {rl.shape} -> {RAW_LONG_CSV}")
    print(f"Generated catalog:  {cat.shape} -> {QUESTION_CATALOG_CSV}")
    print(f"Generated Google Forms sample -> {GOOGLE_FORMS_SAMPLE_CSV}")
    print(f"Generated Excel sample -> {EXCEL_SAMPLE_XLSX}")
    print(f"Generated Quick Demo CSV -> {QUICK_DEMO_CSV}")
