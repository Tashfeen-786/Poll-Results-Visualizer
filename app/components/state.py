"""Centralized Streamlit session state loader and sidebar filter engine."""

from __future__ import annotations

import json
from typing import Any, Dict, Tuple

import pandas as pd
import streamlit as st

from src.config import (
    CLEAN_WIDE_CSV,
    CLEANING_REPORT_JSON,
    DEMO_DISPLAY_NAME,
    QUESTION_CATALOG_CSV,
    RAW_WIDE_CSV,
    SURVEY_TITLE,
)
from src.data_generation.generator import build_question_catalog, generate_all_datasets
from src.preprocessing.cleaner import clean_survey_dataframe, save_processed_outputs


def init_session_state() -> None:
    """Initialize session state with the synthetic demo dataset on first load."""
    if "initialized" in st.session_state:
        return

    # Generate datasets automatically if not present on disk
    if not RAW_WIDE_CSV.exists() or not QUESTION_CATALOG_CSV.exists():
        generate_all_datasets(n_respondents=600)

    catalog_df = pd.read_csv(QUESTION_CATALOG_CSV) if QUESTION_CATALOG_CSV.exists() else build_question_catalog()
    raw_df = pd.read_csv(RAW_WIDE_CSV)

    if CLEAN_WIDE_CSV.exists() and CLEANING_REPORT_JSON.exists():
        clean_df = pd.read_csv(CLEAN_WIDE_CSV)
        if "timestamp" in clean_df.columns:
            clean_df["timestamp"] = pd.to_datetime(clean_df["timestamp"], errors="coerce")
        with open(CLEANING_REPORT_JSON, "r", encoding="utf-8") as f:
            report = json.load(f)
    else:
        clean_df, report = clean_survey_dataframe(raw_df, catalog_df)
        save_processed_outputs(clean_df, report, catalog_df)

    st.session_state["initialized"] = True
    st.session_state["display_name"] = DEMO_DISPLAY_NAME
    st.session_state["mode"] = "Guest / Demo Mode"
    st.session_state["dataset_name"] = SURVEY_TITLE
    st.session_state["raw_df"] = raw_df
    st.session_state["clean_df"] = clean_df
    st.session_state["catalog_df"] = catalog_df
    st.session_state["cleaning_report"] = report
    st.session_state["is_uploaded"] = False
    st.session_state["submitted_poll_hashes"] = set()


def reset_to_demo_dataset() -> None:
    """Restore the default synthetic demonstration survey."""
    for key in ["initialized"]:
        if key in st.session_state:
            del st.session_state[key]
    init_session_state()


def load_uploaded_into_state(
    raw_df: pd.DataFrame,
    clean_df: pd.DataFrame,
    catalog_df: pd.DataFrame,
    cleaning_report: Dict[str, Any],
    dataset_name: str,
) -> None:
    """Replace active workspace dataset in session state after confirmed import."""
    st.session_state["raw_df"] = raw_df
    st.session_state["clean_df"] = clean_df
    st.session_state["catalog_df"] = catalog_df
    st.session_state["cleaning_report"] = cleaning_report
    st.session_state["dataset_name"] = dataset_name
    st.session_state["is_uploaded"] = True


def render_sidebar_filters(df: pd.DataFrame) -> Tuple[pd.DataFrame, str]:
    """Render global sidebar filters and return (filtered_df, filter_summary_text)."""
    if df is None or df.empty:
        return pd.DataFrame(), "Dataset is empty"

    filtered = df.copy()
    active_notes = []

    st.sidebar.markdown("### Global Filters")
    if st.sidebar.button("Reset Filters", use_container_width=True, key="btn_reset_filters"):
        for k in ["flt_region", "flt_age", "flt_track", "flt_tool", "flt_dates"]:
            if k in st.session_state:
                del st.session_state[k]
        st.rerun()

    # Region filter
    if "region" in df.columns:
        regions = sorted(df["region"].dropna().astype(str).unique().tolist())
        if regions:
            sel_reg = st.sidebar.multiselect("Region", regions, default=regions, key="flt_region")
            if len(sel_reg) < len(regions):
                filtered = filtered[filtered["region"].isin(sel_reg)]
                active_notes.append(f"Region ({len(sel_reg)}/{len(regions)})")

    # Age Group filter
    if "age_group" in df.columns:
        ages = sorted(df["age_group"].dropna().astype(str).unique().tolist())
        if ages:
            sel_age = st.sidebar.multiselect("Age Group", ages, default=ages, key="flt_age")
            if len(sel_age) < len(ages):
                filtered = filtered[filtered["age_group"].isin(sel_age)]
                active_notes.append(f"Age ({len(sel_age)}/{len(ages)})")

    # Study Track filter
    if "study_track" in df.columns:
        tracks = sorted(df["study_track"].dropna().astype(str).unique().tolist())
        if tracks:
            sel_track = st.sidebar.multiselect("Study Track", tracks, default=tracks, key="flt_track")
            if len(sel_track) < len(tracks):
                filtered = filtered[filtered["study_track"].isin(sel_track)]
                active_notes.append(f"Track ({len(sel_track)}/{len(tracks)})")

    # Preferred Tool filter
    if "preferred_tool" in df.columns:
        tools = sorted(df["preferred_tool"].dropna().astype(str).unique().tolist())
        if tools:
            sel_tool = st.sidebar.multiselect("Preferred Tool", tools, default=tools, key="flt_tool")
            if len(sel_tool) < len(tools):
                filtered = filtered[filtered["preferred_tool"].isin(sel_tool)]
                active_notes.append(f"Tool ({len(sel_tool)}/{len(tools)})")

    # Date Range filter
    if "timestamp" in df.columns:
        ts = pd.to_datetime(df["timestamp"], errors="coerce").dropna()
        if not ts.empty:
            min_d, max_d = ts.min().date(), ts.max().date()
            if min_d < max_d:
                sel_dates = st.sidebar.date_input(
                    "Submission Date Range",
                    value=(min_d, max_d),
                    min_value=min_d,
                    max_value=max_d,
                    key="flt_dates",
                )
                if isinstance(sel_dates, (list, tuple)) and len(sel_dates) == 2:
                    start_d, end_d = sel_dates
                    if start_d > min_d or end_d < max_d:
                        ts_col = pd.to_datetime(filtered["timestamp"], errors="coerce").dt.date
                        filtered = filtered[(ts_col >= start_d) & (ts_col <= end_d)]
                        active_notes.append(f"Dates ({start_d} to {end_d})")

    summary = ", ".join(active_notes) if active_notes else "All records active (no filter restriction)"
    st.sidebar.caption(f"Showing **{len(filtered)}** of **{len(df)}** records")
    return filtered, summary
