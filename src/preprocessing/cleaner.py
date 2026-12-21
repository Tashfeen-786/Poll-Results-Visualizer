"""Complete Pandas/NumPy data cleaning and preprocessing pipeline.

Fixes common survey-cleaning pitfalls:
  - Uses canonical option maps instead of blind .str.title() (preserves "Power BI", "R", etc.)
  - Never converts missing feedback into literal "nan" before computing length or word clouds
  - Never drops entire respondent records just because optional feedback is blank
  - Preserves valid responses to other questions when one question is missing/invalid
  - Never silently coerces out-of-range ratings into valid values (flags & sets to NaN)
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import numpy as np
import pandas as pd

from src.config import (
    AGE_GROUP_CANONICAL_MAP,
    CLEAN_LONG_CSV,
    CLEAN_WIDE_CSV,
    CLEANING_REPORT_JSON,
    PROCESSED_DATA_DIR,
    REGION_CANONICAL_MAP,
    RESOURCE_CANONICAL_MAP,
    STUDY_TRACK_CANONICAL_MAP,
    TOOL_CANONICAL_MAP,
    YES_NO_CANONICAL_MAP,
)
from src.data_generation.generator import build_question_catalog, wide_to_long
from src.validation.validator import validate_dataset


def _normalize_whitespace(value: Any) -> Any:
    """Collapse internal whitespace and strip edges while preserving NaN."""
    if pd.isna(value):
        return np.nan
    s = re.sub(r"\s+", " ", str(value)).strip()
    if s.lower() in ("", "nan", "none", "null", "n/a", "na"):
        return np.nan
    return s


def standardize_category(value: Any, canonical_map: Dict[str, str], fallback_title: bool = False) -> Tuple[Any, bool]:
    """Standardize a single categorical value using canonical lookup map.

    Returns (cleaned_value, was_changed_bool).
    """
    cleaned = _normalize_whitespace(value)
    if pd.isna(cleaned):
        return np.nan, False

    raw_str = str(value)
    key = cleaned.lower()
    if key in canonical_map:
        mapped = canonical_map[key]
        return mapped, (mapped != raw_str)

    if fallback_title:
        mapped = cleaned.title()
        return mapped, (mapped != raw_str)

    return cleaned, (cleaned != raw_str)


def standardize_multiselect(value: Any, canonical_map: Dict[str, str]) -> Tuple[Any, bool]:
    """Standardize delimiter-separated multiple-select answers (| or , or ;)."""
    if pd.isna(value):
        return np.nan, False
    raw = str(value)
    stripped = raw.strip()
    if stripped == "" or stripped.lower() in ("nan", "none", "null", "n/a"):
        return np.nan, False

    if "|" in stripped:
        parts = stripped.split("|")
    elif ";" in stripped:
        parts = stripped.split(";")
    else:
        parts = stripped.split(",")

    normalized = []
    seen = set()
    for p in parts:
        token = re.sub(r"\s+", " ", p).strip()
        if not token:
            continue
        canon = canonical_map.get(token.lower(), token)
        if canon not in seen:
            normalized.append(canon)
            seen.add(canon)

    if not normalized:
        return np.nan, True
    joined = "|".join(normalized)
    return joined, (joined != raw)


def clean_feedback_text(value: Any) -> str:
    """Clean open-text feedback without converting NaN into 'nan'."""
    if pd.isna(value):
        return ""
    s = str(value).strip()
    if s.lower() in ("nan", "none", "null", "n/a", "na"):
        return ""
    # Collapse repeated spaces/tabs/newlines into single spaces
    s = re.sub(r"\s+", " ", s).strip()
    return s


def clean_survey_dataframe(
    raw_df: pd.DataFrame,
    catalog_df: Optional[pd.DataFrame] = None,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Run complete cleaning pipeline on a wide-format survey DataFrame.

    Returns (cleaned_df, cleaning_report_dict).
    """
    if raw_df is None or raw_df.empty:
        return pd.DataFrame(), {
            "raw_rows": 0,
            "cleaned_rows": 0,
            "duplicates_removed": 0,
            "standardized_cells": 0,
            "invalid_ratings_flagged": 0,
            "invalid_timestamps_flagged": 0,
            "records_missing_all_questions_removed": 0,
            "missing_before": [],
            "missing_after": [],
            "invalid_values_table": [],
            "invalid_timestamps_table": [],
        }

    # Audit raw state first
    raw_audit = validate_dataset(raw_df, catalog_df=catalog_df)
    df = raw_df.copy()
    raw_rows = len(df)

    # Trim column headers
    df.columns = [str(c).strip() for c in df.columns]

    # Step 1: Drop exact duplicates & duplicate respondent_id rows (keep first submission)
    exact_dups = int(df.duplicated(keep="first").sum())
    df = df.drop_duplicates(keep="first")

    id_dups_removed = 0
    if "respondent_id" in df.columns:
        df["respondent_id"] = df["respondent_id"].astype(str).str.strip()
        before_id = len(df)
        df = df.drop_duplicates(subset=["respondent_id"], keep="first")
        id_dups_removed = before_id - len(df)
    total_dups_removed = exact_dups + id_dups_removed

    # Step 2: Standardize categorical columns
    standardized_cells = 0
    cat_specs = [
        ("preferred_tool", TOOL_CANONICAL_MAP, False),
        ("overall_satisfied", YES_NO_CANONICAL_MAP, False),
        ("region", REGION_CANONICAL_MAP, True),
        ("age_group", AGE_GROUP_CANONICAL_MAP, False),
        ("study_track", STUDY_TRACK_CANONICAL_MAP, True),
    ]
    for col, cmap, fb in cat_specs:
        if col in df.columns:
            results = [standardize_category(v, cmap, fallback_title=fb) for v in df[col]]
            df[col] = [r[0] for r in results]
            standardized_cells += sum(1 for r in results if r[1])

    # Standardize multiple-select learning_resources
    if "learning_resources" in df.columns:
        ms_results = [standardize_multiselect(v, RESOURCE_CANONICAL_MAP) for v in df["learning_resources"]]
        df["learning_resources"] = [r[0] for r in ms_results]
        standardized_cells += sum(1 for r in ms_results if r[1])

    # Step 3: Validate & convert numerical rating columns (do NOT fabricate valid scores)
    invalid_ratings_flagged = 0
    rating_specs = [
        ("satisfaction_rating", 1.0, 5.0),
        ("recommendation_score", 0.0, 10.0),
    ]
    for col, smin, smax in rating_specs:
        if col in df.columns:
            num_series = pd.to_numeric(df[col], errors="coerce")
            was_present = df[col].notna() & (df[col].astype(str).str.strip() != "")
            bad_non_num = was_present & num_series.isna()
            out_of_range = num_series.notna() & ((num_series < smin) | (num_series > smax))
            bad_mask = bad_non_num | out_of_range
            invalid_ratings_flagged += int(bad_mask.sum())
            num_series = num_series.mask(out_of_range, np.nan)
            # Round clean Likert integer ratings nicely while keeping nullable Int64/float
            df[col] = num_series

    # Step 4: Parse timestamps safely and extract time features
    invalid_ts_flagged = 0
    if "timestamp" in df.columns:
        raw_ts_present = df["timestamp"].notna() & (df["timestamp"].astype(str).str.strip() != "")
        parsed_ts = pd.to_datetime(df["timestamp"], errors="coerce", format="mixed")
        invalid_ts_flagged = int((raw_ts_present & parsed_ts.isna()).sum())
        df["timestamp"] = parsed_ts
        df["date"] = df["timestamp"].dt.date
        df["week"] = df["timestamp"].dt.to_period("W").astype(str).where(df["timestamp"].notna(), np.nan)
        df["month"] = df["timestamp"].dt.to_period("M").astype(str).where(df["timestamp"].notna(), np.nan)
        df["day_of_week"] = df["timestamp"].dt.day_name().where(df["timestamp"].notna(), np.nan)

    # Step 5: Clean open-text feedback & compute accurate text-length features (NaN != "nan"!)
    if "feedback_text" in df.columns:
        cleaned_fb = df["feedback_text"].apply(clean_feedback_text)
        # Keep empty string as NaN in the stored text column? Better: store "" or NaN.
        # Storing np.nan for blank keeps .notna() accurate for valid-response counts!
        df["feedback_text"] = cleaned_fb.replace("", np.nan)
        df["feedback_length"] = cleaned_fb.apply(len).astype(int)
        df["feedback_word_count"] = cleaned_fb.apply(lambda t: len(t.split()) if t else 0).astype(int)

    # Step 6: Remove rows ONLY if ALL survey question columns are missing
    meta_cols = {
        "poll_id", "respondent_id", "timestamp", "age_group", "region", "study_track",
        "date", "week", "month", "day_of_week", "feedback_length", "feedback_word_count",
    }
    question_cols = [c for c in df.columns if c not in meta_cols]
    all_missing_removed = 0
    if question_cols:
        all_q_missing = df[question_cols].isna().all(axis=1)
        all_missing_removed = int(all_q_missing.sum())
        df = df.loc[~all_q_missing].copy()

    df = df.reset_index(drop=True)

    # Audit cleaned state
    clean_audit = validate_dataset(df, catalog_df=catalog_df)

    report = {
        "raw_rows": int(raw_rows),
        "cleaned_rows": int(len(df)),
        "exact_duplicates_removed": int(exact_dups),
        "id_duplicates_removed": int(id_dups_removed),
        "duplicates_removed": int(total_dups_removed),
        "standardized_cells": int(standardized_cells),
        "invalid_ratings_flagged": int(invalid_ratings_flagged),
        "invalid_timestamps_flagged": int(invalid_ts_flagged),
        "records_missing_all_questions_removed": int(all_missing_removed),
        "missing_before": raw_audit["missing_report"].to_dict(orient="records"),
        "missing_after": clean_audit["missing_report"].to_dict(orient="records"),
        "invalid_values_table": raw_audit["invalid_values"].to_dict(orient="records"),
        "invalid_timestamps_table": raw_audit["invalid_timestamps"].to_dict(orient="records"),
        "warnings_before": raw_audit["warnings"],
        "warnings_after": clean_audit["warnings"],
    }
    return df, report


def save_processed_outputs(
    clean_wide_df: pd.DataFrame,
    report: Dict[str, Any],
    catalog_df: Optional[pd.DataFrame] = None,
    output_dir: Optional[Path] = None,
) -> Dict[str, Path]:
    """Persist cleaned wide & long datasets and JSON cleaning summary."""
    target_dir = Path(output_dir) if output_dir else PROCESSED_DATA_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    wide_path = target_dir / CLEAN_WIDE_CSV.name
    long_path = target_dir / CLEAN_LONG_CSV.name
    report_path = target_dir / CLEANING_REPORT_JSON.name

    clean_wide_df.to_csv(wide_path, index=False)

    cat = catalog_df if catalog_df is not None else build_question_catalog()
    clean_long_df = wide_to_long(clean_wide_df, cat)
    clean_long_df.to_csv(long_path, index=False)

    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)

    return {
        "clean_wide_csv": wide_path,
        "clean_long_csv": long_path,
        "cleaning_report_json": report_path,
    }
