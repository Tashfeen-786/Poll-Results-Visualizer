"""Page 6 — Satisfaction & Numerical Rating Analysis."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.ui_components import render_hero, render_kpi_card, render_note, render_section_title
from src.analysis.poll_analyzer import analyze_rating, analyze_rating_by_group
from src.statistics.stats_engine import kruskal_wallis_rating_test
from src.visualization.plotly_charts import plot_rating_boxplot, plot_rating_distribution


def render_satisfaction(df: pd.DataFrame, catalog_df: pd.DataFrame) -> None:
    render_hero(
        badge="LIKERT & RATING ANALYSIS",
        title="Satisfaction & Numerical Rating Analysis",
        subtitle="Explore average, median, spread, top-two-box scores, histograms, boxplots, and non-parametric Kruskal-Wallis group comparisons.",
    )

    if df.empty:
        st.warning("No matching responses under the current filters.")
        return

    rating_qs = []
    if catalog_df is not None and not catalog_df.empty:
        sub = catalog_df[catalog_df["question_type"].isin(["likert", "numeric_rating"])]
        for _, r in sub.iterrows():
            if r["question_column"] in df.columns:
                smin = int(r["scale_min"]) if pd.notna(r["scale_min"]) else (1 if r["question_type"] == "likert" else 0)
                smax = int(r["scale_max"]) if pd.notna(r["scale_max"]) else (5 if r["question_type"] == "likert" else 10)
                rating_qs.append((r["question_id"], r["question_column"], r["question_text"], r["question_type"], smin, smax))

    if not rating_qs:
        st.info("No Likert or numerical rating columns available in the active dataset.")
        return

    labels = [f"{qid} ({smin}–{smax}): {qtext}" for qid, _, qtext, _, smin, smax in rating_qs]
    sel = st.selectbox("Select Rating Question", range(len(labels)), format_func=lambda i: labels[i])
    qid, qcol, qtext, qtype, smin, smax = rating_qs[sel]
    is_likert = qtype == "likert"

    res = analyze_rating(df, qcol, scale_min=smin, scale_max=smax, is_likert=is_likert)
    render_note(res["denominator_note"])

    if res["valid_count"] == 0:
        st.warning("No valid ratings inside the permitted scale under current filters.")
        return

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        render_kpi_card("Average Rating", f"{res['mean']} / {smax}", f"Std dev: {res['std']}", "primary")
    with c2:
        render_kpi_card("Median Rating", f"{res['median']} / {smax}", f"Range: {res['min']}–{res['max']}", "sky")
    with c3:
        render_kpi_card("Valid Ratings", f"{res['valid_count']:,}", f"{res['missing_count']} missing/invalid", "violet")
    with c4:
        t2 = f"{res['top_two_box_pct']}%" if res["top_two_box_pct"] is not None else "N/A"
        render_kpi_card("Top-2 Box (4–5)", t2, "Satisfied + Very Sat.", "accent")
    with c5:
        b2 = f"{res['bottom_two_box_pct']}%" if res["bottom_two_box_pct"] is not None else "N/A"
        render_kpi_card("Bottom-2 Box (1–2)", b2, "Dissatisfied share", "amber")

    ch1, ch2 = st.columns([1.15, 0.95])
    with ch1:
        st.plotly_chart(
            plot_rating_distribution(res["distribution_df"], f"{qid}: Rating Distribution ({smin}–{smax})", is_likert=is_likert),
            use_container_width=True,
        )
    with ch2:
        st.markdown("**Distribution Table**")
        st.dataframe(res["distribution_df"], use_container_width=True, hide_index=True, height=340)

    # Group Comparisons
    avail_groups = [g for g in ["preferred_tool", "region", "age_group", "study_track"] if g in df.columns]
    if avail_groups:
        render_section_title("Rating Distribution & Comparison by Group")
        grp = st.selectbox("Group ratings by:", avail_groups, format_func=lambda x: x.replace("_", " ").title())
        st.plotly_chart(
            plot_rating_boxplot(df, grp, qcol, f"{qid}: Rating Spread by {grp.replace('_', ' ').title()}"),
            use_container_width=True,
        )

        g_df, suppressed = analyze_rating_by_group(df, grp, qcol)
        if not g_df.empty:
            st.dataframe(g_df, use_container_width=True, hide_index=True)
        if suppressed:
            st.caption(f"Privacy safeguard: suppressed groups with n < 5 ({', '.join(suppressed)}).")

        kw = kruskal_wallis_rating_test(df, grp, qcol)
        with st.expander("Optional Statistical Test — Kruskal-Wallis H-Test (Details & Assumptions)"):
            st.write(f"**Result:** {kw['interpretation']}")
            st.write(f"**Assumptions:** {kw['assumption_note']}")
            st.write(f"**Limitations:** {kw['limitation_note']}")
