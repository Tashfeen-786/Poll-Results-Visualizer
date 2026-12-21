"""Comprehensive validation checks for raw and cleaned survey datasets."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd


def audit_missing_values(df: pd.DataFrame, critical_cols: Optional[List[str]] = None) -> pd.DataFrame:
    """Return a structured missing-value report distinguishing critical vs optional fields."""
    if df.empty:
        return pd.DataFrame(columns=["column", "field_type", "missing_count", "missing_pct", "valid_count"])

    critical_set = set(critical_cols or ["preferred_tool", "overall_satisfied", "satisfaction_rating"])
    total = len(df)
    rows = []
    for col in df.columns:
        s = df[col]
        # Treat blank strings as missing for audit purposes
        is_blank = s.isna() | (s.astype(str).str.strip().isin(["", "nan", "NaN", "None", "null", "N/A", "n/a"]))
        miss_count = int(is_blank.sum())
        rows.append(
            {
                "column": col,
                "field_type": "Critical" if col in critical_set else "Optional / Metadata",
                "missing_count": miss_count,
                "missing_pct": round(100.0 * miss_count / total, 2),
                "valid_count": total - miss_count,
            }
        )
    return pd.DataFrame(rows).sort_values(by=["missing_count", "column"], ascending=[False, True]).reset_index(drop=True)


def detect_duplicates(df: pd.DataFrame, subset: Optional[List[str]] = None) -> Dict[str, Any]:
    """Detect exact duplicate rows and duplicate respondent_ids (if present)."""
    exact_mask = df.duplicated(keep="first")
    exact_count = int(exact_mask.sum())

    id_dup_count = 0
    if "respondent_id" in df.columns:
        id_mask = df.duplicated(subset=["respondent_id"], keep="first")
        id_dup_count = int(id_mask.sum())
    elif subset:
        existing = [c for c in subset if c in df.columns]
        if existing:
            id_dup_count = int(df.duplicated(subset=existing, keep="first").sum())

    return {
        "exact_duplicate_rows": exact_count,
        "duplicate_respondent_ids": id_dup_count,
        "total_rows_checked": int(len(df)),
        "duplicate_indices": df.index[exact_mask].tolist(),
    }


def detect_invalid_ratings(
    df: pd.DataFrame,
    column: str,
    scale_min: float,
    scale_max: float,
) -> pd.DataFrame:
    """Identify non-numeric or out-of-range rating entries without altering them."""
    if column not in df.columns or df.empty:
        return pd.DataFrame(columns=["row_index", "respondent_id", "raw_value", "reason"])

    issues = []
    for idx, val in df[column].items():
        if pd.isna(val) or str(val).strip() == "":
            continue
        resp_id = df.at[idx, "respondent_id"] if "respondent_id" in df.columns else f"row-{idx}"
        num = pd.to_numeric(val, errors="coerce")
        if pd.isna(num):
            issues.append(
                {
                    "row_index": int(idx),
                    "respondent_id": str(resp_id),
                    "raw_value": str(val),
                    "reason": "Non-numeric rating value",
                }
            )
        elif num < scale_min or num > scale_max:
            issues.append(
                {
                    "row_index": int(idx),
                    "respondent_id": str(resp_id),
                    "raw_value": str(val),
                    "reason": f"Out of permitted range [{scale_min}, {scale_max}]",
                }
            )
    return pd.DataFrame(issues)


def detect_invalid_timestamps(df: pd.DataFrame, column: str = "timestamp") -> pd.DataFrame:
    """Identify unparseable non-empty timestamp entries."""
    if column not in df.columns or df.empty:
        return pd.DataFrame(columns=["row_index", "respondent_id", "raw_value", "reason"])

    parsed = pd.to_datetime(df[column], errors="coerce", format="mixed")
    issues = []
    for idx, raw_val in df[column].items():
        if pd.isna(raw_val) or str(raw_val).strip() == "":
            issues.append(
                {
                    "row_index": int(idx),
                    "respondent_id": str(df.at[idx, "respondent_id"]) if "respondent_id" in df.columns else f"row-{idx}",
                    "raw_value": "<blank>",
                    "reason": "Missing timestamp",
                }
            )
        elif pd.isna(parsed.loc[idx]):
            issues.append(
                {
                    "row_index": int(idx),
                    "respondent_id": str(df.at[idx, "respondent_id"]) if "respondent_id" in df.columns else f"row-{idx}",
                    "raw_value": str(raw_val),
                    "reason": "Unparseable date/time format",
                }
            )
    return pd.DataFrame(issues)


def validate_dataset(df: pd.DataFrame, catalog_df: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
    """Run complete validation audit on a survey DataFrame."""
    if df is None or df.empty:
        return {
            "is_valid": False,
            "warnings": ["Dataset is empty (0 rows)."],
            "row_count": 0,
            "column_count": 0,
            "missing_report": pd.DataFrame(),
            "duplicate_report": {"exact_duplicate_rows": 0, "duplicate_respondent_ids": 0, "total_rows_checked": 0, "duplicate_indices": []},
            "invalid_values": pd.DataFrame(),
            "invalid_timestamps": pd.DataFrame(),
        }

    warnings: List[str] = []
    critical_cols = []
    if catalog_df is not None and not catalog_df.empty:
        critical_cols = catalog_df.loc[catalog_df["required"] == True, "question_column"].tolist()
    else:
        critical_cols = [c for c in ["preferred_tool", "overall_satisfied", "satisfaction_rating"] if c in df.columns]

    missing_report = audit_missing_values(df, critical_cols=critical_cols)
    dup_report = detect_duplicates(df)

    invalid_frames = []
    if "satisfaction_rating" in df.columns:
        inv_l = detect_invalid_ratings(df, "satisfaction_rating", 1, 5)
        if not inv_l.empty:
            inv_l.insert(0, "column", "satisfaction_rating")
            invalid_frames.append(inv_l)

    if "recommendation_score" in df.columns:
        inv_r = detect_invalid_ratings(df, "recommendation_score", 0, 10)
        if not inv_r.empty:
            inv_r.insert(0, "column", "recommendation_score")
            invalid_frames.append(inv_r)

    invalid_values = pd.concat(invalid_frames, ignore_index=True) if invalid_frames else pd.DataFrame(
        columns=["column", "row_index", "respondent_id", "raw_value", "reason"]
    )
    invalid_ts = detect_invalid_timestamps(df, "timestamp") if "timestamp" in df.columns else pd.DataFrame()

    if dup_report["exact_duplicate_rows"] > 0:
        warnings.append(f"Found {dup_report['exact_duplicate_rows']} exact duplicate row(s).")
    if dup_report["duplicate_respondent_ids"] > dup_report["exact_duplicate_rows"]:
        warnings.append(f"Found {dup_report['duplicate_respondent_ids']} duplicate respondent_id entries.")
    if not invalid_values.empty:
        warnings.append(f"Found {len(invalid_values)} invalid/out-of-range rating value(s).")
    if not invalid_ts.empty:
        warnings.append(f"Found {len(invalid_ts)} missing or unparseable timestamp(s).")

    # Check if any analyzable question columns exist
    meta_only = {"poll_id", "respondent_id", "timestamp", "age_group", "region", "study_track"}
    q_cols = [c for c in df.columns if c not in meta_only]
    if not q_cols:
        warnings.append("No analyzable question columns detected beyond metadata.")

    return {
        "is_valid": len(q_cols) > 0,
        "warnings": warnings,
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_report": missing_report,
        "duplicate_report": dup_report,
        "invalid_values": invalid_values,
        "invalid_timestamps": invalid_ts,
    }
