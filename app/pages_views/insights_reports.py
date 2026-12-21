"""Page 10 — Insights and Exportable Reports."""

from __future__ import annotations

from typing import Any, Dict

import pandas as pd
import streamlit as st

from app.components.ui_components import (
    render_hero,
    render_insight_card,
    render_note,
    render_section_title,
)
from src.analysis.poll_analyzer import build_question_response_summary
from src.insights.insights_engine import generate_insights, insights_to_dataframe
from src.reports.report_exporter import (
    build_excel_report_bytes,
    build_html_report,
    build_markdown_report,
)


def render_insights_reports(
    df: pd.DataFrame,
    catalog_df: pd.DataFrame,
    cleaning_report: Dict[str, Any],
) -> None:
    render_hero(
        badge="DECISION SUPPORT & EXPORTS",
        title="Insights & Analytical Reports",
        subtitle="Transparent rule-based findings separating exact statistics, interpretations, possible explanations, and recommendations — ready for download.",
    )

    if df.empty:
        st.warning("No matching responses under current filters. Adjust sidebar filters to generate reports.")
        return

    insights = generate_insights(df)
    render_note(
        "Analytical integrity note: insights are computed dynamically from the currently filtered dataset. "
        "Correlation never proves causation, and synthetic/convenience polls do not represent entire populations."
    )

    # Export Toolbar
    render_section_title("Export Analytical Reports (Privacy-Safe Aggregates)")
    e1, e2, e3, e4 = st.columns(4)
    with e1:
        excel_bytes = build_excel_report_bytes(df, catalog_df, cleaning_report)
        st.download_button(
            "Download Excel Workbook (.xlsx)",
            data=excel_bytes,
            file_name="poll_analytical_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    with e2:
        md_text = build_markdown_report(df, catalog_df, cleaning_report)
        st.download_button(
            "Download Markdown Report (.md)",
            data=md_text.encode("utf-8"),
            file_name="poll_analytical_report.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with e3:
        html_text = build_html_report(df, catalog_df, cleaning_report)
        st.download_button(
            "Download HTML Report (.html)",
            data=html_text.encode("utf-8"),
            file_name="poll_analytical_report.html",
            mime="text/html",
            use_container_width=True,
        )
    with e4:
        ins_csv = insights_to_dataframe(insights).to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Insights Table (.csv)",
            data=ins_csv,
            file_name="generated_insights.csv",
            mime="text/csv",
            use_container_width=True,
        )

    # Question Summary Table
    render_section_title("Question-Wise Response Summary")
    q_sum = build_question_response_summary(df, catalog_df)
    if not q_sum.empty:
        st.dataframe(q_sum, use_container_width=True, hide_index=True)

    # All Insight Cards
    render_section_title(f"Structured Findings & Recommendations ({len(insights)} Insights)")
    cat_filter = sorted(list({ins["category"] for ins in insights}))
    sel_cats = st.multiselect("Filter insights by category", cat_filter, default=cat_filter)
    for ins in insights:
        if ins["category"] in sel_cats:
            render_insight_card(ins)
