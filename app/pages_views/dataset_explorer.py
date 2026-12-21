"""Page 3 — Dataset Explorer & Data Quality Report."""

from __future__ import annotations

from typing import Any, Dict

import pandas as pd
import streamlit as st

from app.components.ui_components import render_hero, render_kpi_card, render_note, render_section_title


def render_dataset_explorer(
    raw_df: pd.DataFrame,
    clean_df: pd.DataFrame,
    catalog_df: pd.DataFrame,
    cleaning_report: Dict[str, Any],
) -> None:
    render_hero(
        badge="DATA QUALITY & EXPLORATION",
        title="Dataset Explorer & Cleaning Audit",
        subtitle="Inspect raw vs. cleaned survey records, column schemas, missing-value reports, removed duplicates, and flagged invalid entries.",
    )

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        render_kpi_card("Raw Rows", f"{cleaning_report.get('raw_rows', len(raw_df)):,}", "Before cleaning", "primary")
    with c2:
        render_kpi_card("Cleaned Rows", f"{cleaning_report.get('cleaned_rows', len(clean_df)):,}", "After deduplication", "accent")
    with c3:
        render_kpi_card("Duplicates Removed", f"{cleaning_report.get('duplicates_removed', 0)}", "Exact & duplicate IDs", "amber")
    with c4:
        render_kpi_card("Standardized Cells", f"{cleaning_report.get('standardized_cells', 0)}", "Case/whitespace/alias", "sky")
    with c5:
        render_kpi_card("Invalid Flagged", f"{cleaning_report.get('invalid_ratings_flagged', 0) + cleaning_report.get('invalid_timestamps_flagged', 0)}", "Ratings + timestamps", "violet")

    tab_clean, tab_raw, tab_quality, tab_schema = st.tabs(
        ["Cleaned Dataset (Filtered)", "Raw Dataset", "Data Quality Audit Report", "Schema & Question Catalog"]
    )

    with tab_clean:
        render_note("Showing anonymized records (no names, emails, or phone numbers). Valid closed-ended answers are preserved even when optional feedback is blank.")
        search_q = st.text_input("Search cleaned records (e.g., Python, North, RESP-0012)", "")
        view_df = clean_df.copy()
        if search_q.strip():
            mask = view_df.astype(str).apply(lambda r: r.str.contains(search_q.strip(), case=False, na=False)).any(axis=1)
            view_df = view_df.loc[mask]
        st.caption(f"Displaying {len(view_df)} of {len(clean_df)} filtered cleaned rows")
        st.dataframe(view_df, use_container_width=True, height=390)

        st.download_button(
            "Download Cleaned Dataset (CSV)",
            data=clean_df.to_csv(index=False).encode("utf-8"),
            file_name="poll_responses_clean_filtered.csv",
            mime="text/csv",
        )

    with tab_raw:
        st.caption(f"Raw dataset before cleaning: {raw_df.shape[0]} rows × {raw_df.shape[1]} columns")
        st.dataframe(raw_df.head(200), use_container_width=True, height=400)

    with tab_quality:
        render_section_title("Missing-Value Comparison (Before vs. After Cleaning)")
        mb = pd.DataFrame(cleaning_report.get("missing_before", []))
        ma = pd.DataFrame(cleaning_report.get("missing_after", []))
        q1, q2 = st.columns(2)
        with q1:
            st.markdown("**Before Cleaning**")
            if not mb.empty:
                st.dataframe(mb, use_container_width=True, hide_index=True)
            else:
                st.info("No missing-value audit available.")
        with q2:
            st.markdown("**After Cleaning**")
            if not ma.empty:
                st.dataframe(ma, use_container_width=True, hide_index=True)
            else:
                st.info("No missing-value audit available.")

        render_section_title("Flagged Invalid Rating Values (Not Silently Altered)")
        inv_df = pd.DataFrame(cleaning_report.get("invalid_values_table", []))
        if not inv_df.empty:
            st.dataframe(inv_df, use_container_width=True, hide_index=True)
        else:
            st.success("Zero invalid or out-of-range rating entries detected.")

        render_section_title("Flagged Invalid / Blank Timestamps")
        inv_ts = pd.DataFrame(cleaning_report.get("invalid_timestamps_table", []))
        if not inv_ts.empty:
            st.dataframe(inv_ts, use_container_width=True, hide_index=True)
        else:
            st.success("All timestamps parsed successfully.")

    with tab_schema:
        render_section_title("Column Data Types & Non-Null Counts (Cleaned)")
        schema_rows = []
        for col in clean_df.columns:
            schema_rows.append(
                {
                    "Column": col,
                    "Data Type": str(clean_df[col].dtype),
                    "Non-Null": int(clean_df[col].notna().sum()),
                    "Null": int(clean_df[col].isna().sum()),
                    "Unique Values": int(clean_df[col].nunique(dropna=True)),
                }
            )
        st.dataframe(pd.DataFrame(schema_rows), use_container_width=True, hide_index=True)

        render_section_title("Survey Question Catalog")
        if catalog_df is not None and not catalog_df.empty:
            st.dataframe(catalog_df, use_container_width=True, hide_index=True)
        else:
            st.info("No question catalog metadata available.")
