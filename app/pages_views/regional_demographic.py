"""Page 7 — Regional & Demographic Analysis."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.ui_components import render_hero, render_note, render_section_title
from src.analysis.poll_analyzer import analyze_group_comparison, analyze_rating_by_group
from src.config import MIN_GROUP_SIZE
from src.statistics.stats_engine import chi_square_association_test
from src.visualization.plotly_charts import plot_grouped_bar_comparison, plot_stacked_comparison


def render_regional_demographic(df: pd.DataFrame) -> None:
    render_hero(
        badge="REGIONAL & DEMOGRAPHIC SEGMENTS",
        title="Regional & Demographic Comparisons",
        subtitle="Compare preferences and satisfaction across regions, age groups, and academic tracks. Aggregate groups below the privacy threshold (n < 5) are automatically suppressed.",
    )

    if df.empty:
        st.warning("No matching responses under the current filters.")
        return

    group_cols = [c for c in ["region", "age_group", "study_track"] if c in df.columns]
    target_cols = [c for c in ["preferred_tool", "overall_satisfied"] if c in df.columns]

    if not group_cols or not target_cols:
        st.info("Regional or demographic columns are not available in this dataset.")
        return

    c1, c2 = st.columns(2)
    with c1:
        grp_col = st.selectbox("Select Grouping Dimension", group_cols, format_func=lambda x: x.replace("_", " ").title())
    with c2:
        tgt_col = st.selectbox("Select Survey Question / Metric", target_cols, format_func=lambda x: x.replace("_", " ").title())

    comp = analyze_group_comparison(df, grp_col, tgt_col, min_group_size=MIN_GROUP_SIZE)
    render_note(comp["privacy_note"])

    if comp["crosstab_pct"].empty:
        st.warning("No qualifying groups meet the minimum privacy threshold under the active filters.")
        return

    ch1, ch2 = st.columns(2)
    with ch1:
        st.plotly_chart(
            plot_stacked_comparison(comp["crosstab_pct"], f"{tgt_col.replace('_', ' ').title()} Share by {grp_col.replace('_', ' ').title()} (%)"),
            use_container_width=True,
        )
    with ch2:
        st.plotly_chart(
            plot_grouped_bar_comparison(comp["crosstab_counts"], f"{tgt_col.replace('_', ' ').title()} Counts by {grp_col.replace('_', ' ').title()}"),
            use_container_width=True,
        )

    render_section_title("Cross-Tabulation Tables")
    t1, t2 = st.tabs(["Within-Group Percentages (%)", "Raw Vote Counts"])
    with t1:
        st.dataframe(comp["crosstab_pct"], use_container_width=True)
    with t2:
        st.dataframe(comp["crosstab_counts"], use_container_width=True)

    # Optional Chi-square test of association
    chi = chi_square_association_test(df, grp_col, tgt_col)
    with st.expander("Optional Statistical Test — Chi-Square Test of Independence"):
        st.write(f"**Result:** {chi['interpretation']}")
        if chi.get("valid"):
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Chi-Square (χ²)", f"{chi['chi2_statistic']:.2f}")
            m2.metric("p-value", f"{chi['p_value']:.4g}")
            m3.metric("Cramér's V", f"{chi['cramers_v']:.3f}")
            m4.metric("Expected ≥ 5", f"{chi['pct_expected_ge_5']}%")
        st.write(f"**Assumptions:** {chi['assumption_note']}")
        st.write(f"**Limitations:** {chi['limitation_note']}")

    # Regional / Demographic satisfaction comparison table
    if "satisfaction_rating" in df.columns:
        render_section_title(f"Satisfaction Rating (1–5) by {grp_col.replace('_', ' ').title()}")
        sat_grp, sup = analyze_rating_by_group(df, grp_col, "satisfaction_rating", min_group_size=MIN_GROUP_SIZE)
        if not sat_grp.empty:
            st.dataframe(sat_grp, use_container_width=True, hide_index=True)
        if sup:
            st.caption(f"Suppressed small groups (n < {MIN_GROUP_SIZE}): {', '.join(sup)}")
