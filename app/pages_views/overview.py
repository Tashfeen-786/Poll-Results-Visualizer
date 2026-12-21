"""Page 1 — Overview Dashboard."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.ui_components import (
    render_hero,
    render_insight_card,
    render_kpi_card,
    render_note,
    render_section_title,
)
from src.analysis.poll_analyzer import (
    analyze_single_choice,
    analyze_trends,
    build_question_response_summary,
    get_overview_kpis,
)
from src.insights.insights_engine import generate_insights
from src.visualization.plotly_charts import (
    plot_question_completeness,
    plot_single_choice_bar,
    plot_trends_line,
)


def render_overview(df: pd.DataFrame, catalog_df: pd.DataFrame, filter_summary: str) -> None:
    dataset_name = st.session_state.get("dataset_name", "Synthetic Demo Survey")
    render_hero(
        badge="OVERVIEW DASHBOARD • SYNTHETIC DEMO" if not st.session_state.get("is_uploaded") else "OVERVIEW DASHBOARD • UPLOADED DATA",
        title="Poll Results Visualizer",
        subtitle=f"{dataset_name} — Interactive survey analytics turning raw responses into clean metrics, visuals, and transparent insights.",
    )
    render_note(f"Active filter scope: {filter_summary}  |  Showing {len(df)} respondent record(s).")

    if df.empty:
        st.warning("No survey responses match the current filters. Use 'Reset Filters' in the sidebar.")
        return

    kpis = get_overview_kpis(df, catalog_df)

    # KPI Row
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        render_kpi_card("Respondents", f"{kpis['total_respondents']:,}", f"{kpis['feedback_count']} comments", "primary")
    with c2:
        render_kpi_card("Valid Responses", f"{kpis['total_valid_responses']:,}", f"Across {kpis['num_questions']} questions", "sky")
    with c3:
        render_kpi_card("Top Tool (Q1)", kpis["most_popular_option"], f"{kpis['most_popular_pct']}% valid share", "violet")
    with c4:
        sat_val = f"{kpis['avg_satisfaction']} / 5" if kpis["avg_satisfaction"] is not None else "N/A"
        sat_sub = f"Median: {kpis['median_satisfaction']}" if kpis["median_satisfaction"] is not None else "No Likert column"
        render_kpi_card("Avg Satisfaction", sat_val, sat_sub, "accent")
    with c5:
        yn_val = f"{kpis['yes_pct']}%" if kpis["yes_pct"] is not None else "N/A"
        render_kpi_card("Overall 'Yes'", yn_val, f"Rec: {kpis['avg_recommendation']}/10" if kpis["avg_recommendation"] is not None else "Q3 binary share", "amber")

    # Charts Row 1
    render_section_title("Response Highlights & Submission Activity")
    col_l, col_r = st.columns([1.15, 1.0])
    with col_l:
        if "preferred_tool" in df.columns:
            mc = analyze_single_choice(df, "preferred_tool")
            st.plotly_chart(
                plot_single_choice_bar(mc["summary_df"], f"Q1: Preferred Tool Vote Distribution (n = {mc['valid_count']})"),
                use_container_width=True,
            )
        else:
            st.info("No 'preferred_tool' column in active dataset. Open Multiple-Choice Analysis to select any question.")
    with col_r:
        if "timestamp" in df.columns:
            weekly = analyze_trends(df, freq="W")
            st.plotly_chart(
                plot_trends_line(weekly, "Weekly Response Submissions"),
                use_container_width=True,
            )
        else:
            st.info("No timestamp column available for submission trend chart.")

    # Charts Row 2 — Question Completeness
    render_section_title("Survey Question Completeness Summary")
    q_sum = build_question_response_summary(df, catalog_df)
    if not q_sum.empty:
        qc1, qc2 = st.columns([1.05, 1.15])
        with qc1:
            st.plotly_chart(plot_question_completeness(q_sum, "Valid Response Rate by Question (%)"), use_container_width=True)
        with qc2:
            st.dataframe(
                q_sum[["question_id", "question_type", "valid_responses", "missing_responses", "completion_rate_pct"]].rename(
                    columns={
                        "question_id": "ID",
                        "question_type": "Type",
                        "valid_responses": "Valid",
                        "missing_responses": "Missing",
                        "completion_rate_pct": "Completion %",
                    }
                ),
                use_container_width=True,
                hide_index=True,
                height=310,
            )

    # Top Insights
    render_section_title("Main Generated Insights (Rule-Based & Transparent)")
    insights = generate_insights(df)
    ic1, ic2 = st.columns(2)
    for i, ins in enumerate(insights[:4]):
        with ic1 if i % 2 == 0 else ic2:
            render_insight_card(ins)
