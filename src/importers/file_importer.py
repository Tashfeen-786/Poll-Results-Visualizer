"""Safe CSV, Excel, and Google Forms survey importer with automatic column mapping."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

from src.config import COLUMN_ALIASES, SUPPORTED_UPLOAD_EXTENSIONS, SURVEY_ID


def validate_upload_extension(filename: str) -> Tuple[bool, str]:
    """Validate uploaded filename extension without touching the filesystem."""
    if not filename or not isinstance(filename, str):
        return False, "Missing or invalid filename."
    ext = Path(filename).suffix.lower()
    if ext not in SUPPORTED_UPLOAD_EXTENSIONS:
        allowed = ", ".join(sorted(SUPPORTED_UPLOAD_EXTENSIONS))
        return False, f"Unsupported file type '{ext}'. Allowed formats: {allowed}."
    return True, ext


def load_survey_file(
    source: Union[str, Path, io.BytesIO],
    filename: Optional[str] = None,
    sheet_name: Optional[Union[str, int]] = 0,
) -> Tuple[pd.DataFrame, Dict[str, object]]:
    """Load a CSV or Excel survey file safely and return (DataFrame, metadata).

    Raises ValueError with clear user-facing messages on invalid or empty files.
    """
    if isinstance(source, (str, Path)):
        path = Path(source)
        # Safety check: reject path traversal null bytes
        if "\x00" in str(path):
            raise ValueError("Invalid file path.")
        if not path.exists():
            raise ValueError(f"File not found: {path.name}")
        name = filename or path.name
        ok, ext_or_msg = validate_upload_extension(name)
        if not ok:
            raise ValueError(ext_or_msg)
        ext = ext_or_msg
        file_bytes = path.read_bytes()
    else:
        name = filename or "uploaded_file.csv"
        ok, ext_or_msg = validate_upload_extension(name)
        if not ok:
            raise ValueError(ext_or_msg)
        ext = ext_or_msg
        file_bytes = source.getvalue() if hasattr(source, "getvalue") else source.read()

    if not file_bytes or len(file_bytes) == 0:
        raise ValueError("Uploaded file is empty (0 bytes).")

    sheet_names: List[str] = []
    if ext == ".csv":
        df = None
        last_err = None
        for enc in ("utf-8-sig", "utf-8", "latin-1", "cp1252"):
            try:
                df = pd.read_csv(io.BytesIO(file_bytes), encoding=enc)
                break
            except Exception as exc:
                last_err = exc
        if df is None:
            raise ValueError(f"Unable to parse CSV file: {last_err}")
        source_format = "Google Forms CSV" if is_google_forms_format(df.columns.tolist()) else "CSV"
    else:
        try:
            excel = pd.ExcelFile(io.BytesIO(file_bytes), engine="openpyxl")
            sheet_names = list(excel.sheet_names)
            if not sheet_names:
                raise ValueError("Excel workbook contains no sheets.")
            target_sheet = sheet_name if sheet_name in sheet_names else sheet_names[0]
            df = excel.parse(target_sheet)
        except Exception as exc:
            raise ValueError(f"Unable to read Excel workbook: {exc}")
        source_format = "Excel Workbook"

    # Strip whitespace from column headers
    df.columns = [str(c).strip() for c in df.columns]

    if df.empty or len(df.columns) == 0:
        raise ValueError("The uploaded file contains no survey rows or columns.")

    meta = {
        "filename": Path(name).name,
        "extension": ext,
        "format_detected": source_format,
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "sheet_names": sheet_names,
        "columns": df.columns.tolist(),
    }
    return df, meta


def list_excel_sheets(source: Union[str, Path, io.BytesIO]) -> List[str]:
    """Return sheet names of an Excel workbook."""
    if isinstance(source, (str, Path)):
        raw = Path(source).read_bytes()
    else:
        raw = source.getvalue() if hasattr(source, "getvalue") else source.read()
    with pd.ExcelFile(io.BytesIO(raw), engine="openpyxl") as excel:
        return list(excel.sheet_names)


def is_google_forms_format(columns: List[str]) -> bool:
    """Heuristic check for typical Google Forms CSV export headers."""
    if not columns:
        return False
    norm_cols = [c.strip().lower() for c in columns]
    has_timestamp = norm_cols[0] in ("timestamp", "date", "submitted at")
    has_question_headers = sum(1 for c in norm_cols if "?" in c or len(c) > 28) >= 2
    return has_timestamp and has_question_headers


def detect_column_mapping(columns: List[str]) -> Dict[str, Optional[str]]:
    """Suggest canonical column mappings from uploaded column names."""
    mapping: Dict[str, Optional[str]] = {k: None for k in COLUMN_ALIASES}
    used_cols = set()

    norm_map = {c: c.strip().lower() for c in columns}

    # Exact alias match first
    for canonical, aliases in COLUMN_ALIASES.items():
        alias_set = {a.lower() for a in aliases}
        for col, norm_col in norm_map.items():
            if col in used_cols:
                continue
            if norm_col in alias_set:
                mapping[canonical] = col
                used_cols.add(col)
                break

    # Substring fallback match for descriptive headers (e.g., Google Forms exports)
    for canonical, aliases in COLUMN_ALIASES.items():
        if mapping[canonical] is not None:
            continue
        for col, norm_col in norm_map.items():
            if col in used_cols:
                continue
            if any(len(a) >= 4 and a.lower() in norm_col for a in aliases):
                mapping[canonical] = col
                used_cols.add(col)
                break

    return mapping


def infer_question_type(series: pd.Series, col_name: str = "") -> str:
    """Infer likely survey question type for an arbitrary column."""
    non_null = series.dropna()
    if non_null.empty:
        return "open_text"

    name_low = col_name.lower()
    str_vals = non_null.astype(str).str.strip()
    non_empty = str_vals[str_vals != ""]
    if non_empty.empty:
        return "open_text"

    # Numeric check
    numeric = pd.to_numeric(non_empty, errors="coerce")
    if numeric.notna().mean() >= 0.85:
        mn, mx = numeric.min(), numeric.max()
        if mn >= 1 and mx <= 5 and numeric.nunique() <= 6:
            return "likert"
        if mn >= 0 and mx <= 10:
            return "numeric_rating"
        return "numeric_rating"

    # Yes/No check
    low_unique = set(non_empty.str.lower().unique())
    if low_unique.issubset({"yes", "no", "y", "n", "true", "false"}) and len(low_unique) <= 2:
        return "yes_no"

    # Multiple-select check (delimiters | or ;)
    if "select all" in name_low or non_empty.str.contains(r"\||;", regex=True).mean() >= 0.35:
        return "multiple_select"

    # Comma-separated multiple-select heuristic when values look like lists of short phrases
    comma_rate = non_empty.str.contains(",", regex=False).mean()
    avg_len = non_empty.str.len().mean()
    if comma_rate >= 0.5 and avg_len < 120 and ("resource" in name_low or "option" in name_low or non_empty.nunique() > 10):
        return "multiple_select"

    # Single-choice vs open-text heuristic
    nunique = non_empty.nunique()
    if nunique <= 15 and avg_len <= 40:
        return "single_choice"

    return "open_text"


def apply_column_mapping(
    df: pd.DataFrame,
    mapping: Dict[str, Optional[str]],
    poll_id: str = "UPLOADED-POLL",
) -> pd.DataFrame:
    """Apply user-confirmed column mapping while preserving unmapped columns."""
    rename_dict = {}
    for canonical, source_col in mapping.items():
        if source_col and source_col in df.columns and source_col != canonical:
            rename_dict[source_col] = canonical

    mapped_df = df.rename(columns=rename_dict).copy()

    # Ensure poll_id and anonymous respondent_id exist
    if "poll_id" not in mapped_df.columns:
        mapped_df["poll_id"] = poll_id

    if "respondent_id" not in mapped_df.columns:
        mapped_df["respondent_id"] = [f"UPL-{i:04d}" for i in range(1, len(mapped_df) + 1)]

    # Normalize Google Forms comma-separated multi-select into pipe-delimited if detected
    if "learning_resources" in mapped_df.columns:
        col_s = mapped_df["learning_resources"].dropna().astype(str)
        if not col_s.empty and col_s.str.contains(",", regex=False).mean() > 0.3 and col_s.str.contains(r"\|", regex=True).mean() < 0.1:
            mapped_df["learning_resources"] = mapped_df["learning_resources"].apply(
                lambda x: "|".join(p.strip() for p in str(x).split(",") if p.strip())
                if pd.notna(x) and str(x).strip() != ""
                else np.nan
            )

    return mapped_df


def build_dynamic_catalog(
    df: pd.DataFrame,
    question_types_override: Optional[Dict[str, str]] = None,
    poll_id: str = SURVEY_ID,
) -> pd.DataFrame:
    """Create a question catalog for any mapped or custom uploaded survey DataFrame."""
    meta_cols = {"poll_id", "respondent_id", "timestamp", "age_group", "region", "study_track", "date", "week", "month", "day_of_week", "feedback_length", "feedback_word_count"}
    known_texts = {
        "preferred_tool": "Which primary analytics or learning tool do you prefer?",
        "learning_resources": "Which additional learning resources do you use regularly? (Select all that apply)",
        "overall_satisfied": "Are you satisfied with your selected primary tool overall?",
        "satisfaction_rating": "How satisfied are you with the learning resources available for your preferred tool?",
        "recommendation_score": "How likely are you to recommend this tool to a fellow student? (0–10)",
        "feedback_text": "What improvement would you suggest for your preferred tool or learning resources?",
    }
    known_types = {
        "preferred_tool": "single_choice",
        "learning_resources": "multiple_select",
        "overall_satisfied": "yes_no",
        "satisfaction_rating": "likert",
        "recommendation_score": "numeric_rating",
        "feedback_text": "open_text",
    }

    rows = []
    q_num = 1
    for col in df.columns:
        if col in meta_cols:
            continue
        if question_types_override and col in question_types_override:
            qtype = question_types_override[col]
        elif col in known_types:
            qtype = known_types[col]
        else:
            qtype = infer_question_type(df[col], col)

        scale_min = 1 if qtype == "likert" else (0 if qtype == "numeric_rating" else np.nan)
        scale_max = 5 if qtype == "likert" else (10 if qtype == "numeric_rating" else np.nan)
        qtext = known_texts.get(col, col.replace("_", " ").strip().capitalize())

        rows.append(
            {
                "poll_id": poll_id,
                "question_id": f"Q{q_num}",
                "question_column": col,
                "question_text": qtext,
                "question_type": qtype,
                "allowed_options": "",
                "scale_min": scale_min,
                "scale_max": scale_max,
                "required": qtype in ("single_choice", "yes_no", "likert"),
            }
        )
        q_num += 1

    return pd.DataFrame(rows)
