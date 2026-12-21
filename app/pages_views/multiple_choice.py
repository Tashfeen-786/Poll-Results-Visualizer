"""Page 4 — Multiple-Choice & Multiple-Select Analysis."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.ui_components import render_hero, render_kpi_card, render_note, render_section_title
from src.analysis.poll_analyzer import analyze_multiple_select, analyze_single_choice
from src.statistics.stats_engine import proportion_ci_table
from src.visualization.plotly_charts import (
    plot_multiple_select_bar,
    plot_single_choice_bar,
    plot_single_choice_pie,
)


def render_multiple_choice(df: pd.DataFrame, catalog_df: pd.DataFrame) -> None:
    render_hero(
        badge="OPTION-WISE ANALYSIS",
        title="Multiple-Choice & Multiple-Select Analysis",
        subtitle="Compare vote counts, exact percentages, and 95% Wilson confidence intervals. Handles both single-choice and multiple-select questions with explicit denominators.",
    )

    if df.empty:
        st.warning("No matching responses under the current filters.")
        return

    # Build selector from catalog + fallback
    mc_questions = []
    if catalog_df is not None and not catalog_df.empty:
        sub = catalog_df[catalog_df["question_type"].isin(["single_choice", "multiple_select"])]
        for _, row in sub.iterrows():
            if row["question_column"] in df.columns:
                mc_questions.append((row["question_id"], row["question_column"], row["question_text"], row["question_type"]))

    if not mc_questions:
        st.info("No single-choice or multiple-select questions found in the active dataset.")
        return

    labels = [f"{qid} ({qtype.replace('_', ' ').title()}): {qtext}" for qid, _, qtext, qtype in mc_questions]
    chosen_idx = st.selectbox("Select Question to Analyze", range(len(labels)), format_func=lambda i: labels[i])
    qid, qcol, qtext, qtype = mc_questions[chosen_idx]

    if qtype == "single_choice":
        res = analyze_single_choice(df, qcol)
        render_note(res["denominator_note"])

        if res["valid_count"] == 0:
            st.warning("No valid answers for this question under current filters.")
            return

        top = res["top_option"]
        least = res["least_option"]
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            render_kpi_card("Valid Respondents", f"{res['valid_count']:,}", f"{res['missing_count']} missing excluded", "primary")
        with c2:
            render_kpi_card("Most Preferred", top["option"], f"{top['count']} votes ({top['percentage']}%)", "accent")
        with c3:
            render_kpi_card("Least Preferred", least["option"], f"{least['count']} votes ({least['percentage']}%)", "amber")
        with c4:
            render_kpi_card("Total Options", f"{len(res['summary_df'])}", f"Question {qid}", "sky")

        ch1, ch2 = st.columns([1.25, 0.95])
        with ch1:
            st.plotly_chart(plot_single_choice_bar(res["summary_df"], f"{qid}: Vote Counts & Share"), use_container_width=True)
        with ch2:
            if len(res["summary_df"]) <= 7:
                st.plotly_chart(plot_single_choice_pie(res["summary_df"], f"{qid}: Percentage Share"), use_container_width=True)
            else:
                st.info("More than 7 options detected — using bar chart rather than pie chart for readability.")

        render_section_title("Exact Vote Table with 95% Wilson Confidence Intervals")
        ci_df = proportion_ci_table(res["summary_df"])
        st.dataframe(ci_df, use_container_width=True, hide_index=True)
        st.caption("Confidence interval caution: assumes independent random sampling. For synthetic or convenience samples, intervals describe internal binomial uncertainty only.")

    else:
        res = analyze_multiple_select(df, qcol)
        render_note(res["denominator_note"])

        if res["valid_respondents"] == 0:
            st.warning("No valid multiple-select answers under current filters.")
            return

        top = res["top_option"]
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            render_kpi_card("Valid Respondents", f"{res['valid_respondents']:,}", f"{res['missing_count']} missing excluded", "primary")
        with c2:
            render_kpi_card("Total Selections", f"{res['total_selections']:,}", f"Avg {res['avg_selections_per_respondent']} / resp.", "sky")
        with c3:
            render_kpi_card("Top Selected", top["option"], f"{top['pct_of_respondents']}% of respondents", "accent")
        with c4:
            render_kpi_card("Sum of % of Resp.", f"{res['pct_of_respondents_sum']}%", "Exceeds 100% (multi-select)", "violet")

        st.plotly_chart(
            plot_multiple_select_bar(res["summary_df"], f"{qid}: Multiple-Select Option Adoption (% of Valid Respondents)"),
            use_container_width=True,
        )

        render_section_title("Multiple-Select Summary Table (Respondents vs. Selections)")
        st.dataframe(res["summary_df"], use_container_width=True, hide_index=True)
