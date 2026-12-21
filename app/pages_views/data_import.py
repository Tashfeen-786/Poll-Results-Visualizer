"""Page 2 — Data Import (CSV, Excel, Google Forms CSV, Column Mapping & Validation)."""

from __future__ import annotations

import io
from pathlib import Path

import pandas as pd
import streamlit as st

from app.components.state import load_uploaded_into_state, reset_to_demo_dataset
from app.components.ui_components import render_hero, render_note, render_section_title, render_warning_box
from src.config import (
    COLUMN_ALIASES,
    EXCEL_SAMPLE_XLSX,
    GOOGLE_FORMS_SAMPLE_CSV,
    QUESTION_TYPES,
    QUICK_DEMO_CSV,
)
from src.importers.file_importer import (
    apply_column_mapping,
    build_dynamic_catalog,
    detect_column_mapping,
    infer_question_type,
    list_excel_sheets,
    load_survey_file,
)
from src.preprocessing.cleaner import clean_survey_dataframe
from src.validation.validator import validate_dataset


def render_data_import() -> None:
    render_hero(
        badge="DATA IMPORT & MAPPING",
        title="Import Survey & Poll Datasets",
        subtitle="Upload CSV files, Excel workbooks (.xlsx/.xls), or Google Forms CSV exports. Auto-detects column aliases, validates data quality, and cleans before analysis.",
    )

    col_src, col_act = st.columns([2, 1])
    with col_src:
        uploaded = st.file_uploader(
            "Upload Poll / Survey File (.csv, .xlsx, .xls)",
            type=["csv", "xlsx", "xls"],
            help="Columns can use common variations like Timestamp/Date, Preferred Tool/Answer, Satisfaction/Rating, Feedback/Comment.",
        )
    with col_act:
        st.markdown("**Or Try a Bundled Sample File:**")
        if st.button("Load Google Forms Sample (120 rows)", use_container_width=True):
            _stage_local_sample(GOOGLE_FORMS_SAMPLE_CSV, "Google Forms Sample Export (120 rows)")
        if st.button("Load Excel Sample Workbook (200 rows)", use_container_width=True):
            _stage_local_sample(EXCEL_SAMPLE_XLSX, "Excel Sample Survey (200 rows)")
        if st.button("Load Quick Demo CSV (40 messy rows)", use_container_width=True):
            _stage_local_sample(QUICK_DEMO_CSV, "Quick Demo CSV (40 messy rows)")
        if st.button("Restore Default Synthetic Survey (600 rows)", use_container_width=True):
            reset_to_demo_dataset()
            st.session_state.pop("staged_import_bytes", None)
            st.success("Restored default 600-respondent synthetic demonstration survey.")
            st.rerun()

    # Handle newly uploaded file
    if uploaded is not None:
        raw_bytes = uploaded.getvalue()
        st.session_state["staged_import_bytes"] = raw_bytes
        st.session_state["staged_import_name"] = uploaded.name

    # If a file is staged, walk through the 10-step import workflow
    if "staged_import_bytes" in st.session_state:
        raw_bytes = st.session_state["staged_import_bytes"]
        filename = st.session_state.get("staged_import_name", "dataset.csv")
        ext = Path(filename).suffix.lower()

        selected_sheet = 0
        if ext in (".xlsx", ".xls"):
            try:
                sheets = list_excel_sheets(io.BytesIO(raw_bytes))
                selected_sheet = st.selectbox("Select Excel Sheet", sheets, index=0)
            except Exception as exc:
                st.error(f"Could not inspect Excel sheets: {exc}")
                return

        try:
            raw_df, meta = load_survey_file(io.BytesIO(raw_bytes), filename=filename, sheet_name=selected_sheet)
        except Exception as exc:
            st.error(f"Import failed: {exc}")
            return

        render_section_title(f"Preview & Detected Metadata — {meta['filename']}")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Detected Format", str(meta["format_detected"]))
        m2.metric("Rows", f"{meta['row_count']:,}")
        m3.metric("Columns", f"{meta['column_count']}")
        m4.metric("Sheets", str(len(meta["sheet_names"]) or 1))

        st.dataframe(raw_df.head(12), use_container_width=True)

        # Column Mapping UI
        render_section_title("Step 2 — Confirm Column Mapping")
        render_note("Auto-detected mappings are pre-selected. Leave optional fields as '(Not Present)' if your file does not include them — the dashboard handles missing optional columns gracefully.")

        suggested = detect_column_mapping(raw_df.columns.tolist())
        options = ["(Not Present)"] + raw_df.columns.tolist()

        user_mapping = {}
        map_cols = st.columns(3)
        canonical_labels = {
            "respondent_id": "Respondent ID (optional)",
            "timestamp": "Timestamp / Date (optional)",
            "age_group": "Age Group (optional)",
            "region": "Region (optional)",
            "study_track": "Study Track / Group (optional)",
            "preferred_tool": "Preferred Tool / Primary MCQ",
            "learning_resources": "Multiple-Select Question",
            "overall_satisfied": "Yes / No Question",
            "satisfaction_rating": "Likert Rating (1–5)",
            "recommendation_score": "Numeric Rating (0–10)",
            "feedback_text": "Open-Text Feedback",
        }
        for i, canonical in enumerate(COLUMN_ALIASES.keys()):
            default_col = suggested.get(canonical)
            idx = options.index(default_col) if default_col in options else 0
            with map_cols[i % 3]:
                choice = st.selectbox(
                    canonical_labels.get(canonical, canonical),
                    options=options,
                    index=idx,
                    key=f"map_{canonical}_{filename}",
                )
                user_mapping[canonical] = None if choice == "(Not Present)" else choice

        mapped_preview = apply_column_mapping(raw_df, user_mapping, poll_id=f"IMP-{Path(filename).stem[:16].upper()}")

        # Question type override UI
        render_section_title("Step 3 — Question Type Configuration")
        meta_cols = {"poll_id", "respondent_id", "timestamp", "age_group", "region", "study_track"}
        q_cols = [c for c in mapped_preview.columns if c not in meta_cols]
        q_overrides = {}
        if q_cols:
            qt_cols = st.columns(min(3, len(q_cols)))
            for i, qcol in enumerate(q_cols[:9]):
                inferred = infer_question_type(mapped_preview[qcol], qcol)
                q_idx = QUESTION_TYPES.index(inferred) if inferred in QUESTION_TYPES else 0
                with qt_cols[i % len(qt_cols)]:
                    q_overrides[qcol] = st.selectbox(
                        f"Type: {qcol[:28]}",
                        QUESTION_TYPES,
                        index=q_idx,
                        key=f"qtype_{qcol}_{filename}",
                    )
        else:
            render_warning_box("No question columns found after mapping. Ensure at least one poll question column exists.")

        catalog_preview = build_dynamic_catalog(mapped_preview, q_overrides)

        # Validation Audit
        render_section_title("Step 4 — Pre-Import Data Quality Checks")
        audit = validate_dataset(mapped_preview, catalog_preview)
        v1, v2, v3, v4 = st.columns(4)
        v1.metric("Exact Duplicates", audit["duplicate_report"]["exact_duplicate_rows"])
        v2.metric("Invalid Ratings", len(audit["invalid_values"]))
        v3.metric("Invalid Timestamps", len(audit["invalid_timestamps"]))
        v4.metric("Ready to Import", "Yes" if audit["is_valid"] else "Needs Mapping")

        for w in audit["warnings"]:
            st.warning(w)

        if st.button("Confirm Import, Clean & Analyze Dataset", type="primary", use_container_width=True, disabled=not audit["is_valid"]):
            clean_df, report = clean_survey_dataframe(mapped_preview, catalog_preview)
            load_uploaded_into_state(mapped_preview, clean_df, catalog_preview, report, f"Uploaded: {filename}")
            st.success(
                f"Imported and cleaned **{len(clean_df)}** respondent rows "
                f"({report['duplicates_removed']} duplicates removed, {report['standardized_cells']} cells standardized, "
                f"{report['invalid_ratings_flagged']} invalid ratings flagged). Navigate to any analysis page!"
            )
    else:
        render_section_title("Supported Input Formats")
        fmt_df = pd.DataFrame(
            [
                {"Format": "CSV Survey Export", "Extensions": ".csv", "Notes": "UTF-8/Latin-1 auto-encoding detection, flexible column aliases."},
                {"Format": "Excel Workbook", "Extensions": ".xlsx, .xls", "Notes": "Multi-sheet selector included via openpyxl."},
                {"Format": "Google Forms Export", "Extensions": ".csv", "Notes": "Auto-detects full question headers & comma-separated multi-select answers."},
                {"Format": "Project Synthetic Sample", "Extensions": "Built-in", "Notes": "600 respondents, 6 question types, reproducible random seed = 42."},
            ]
        )
        st.dataframe(fmt_df, use_container_width=True, hide_index=True)


def _stage_local_sample(path: Path, label: str) -> None:
    if path.exists():
        st.session_state["staged_import_bytes"] = path.read_bytes()
        st.session_state["staged_import_name"] = path.name
        st.info(f"Staged **{label}** — scroll down to verify column mapping and confirm import.")
    else:
        st.error(f"Sample file not found: {path.name}")
