"""Page 8 — Response Trends Over Time."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.ui_components import render_hero, render_kpi_card, render_note, render_section_title
from src.analysis.poll_analyzer import analyze_trends
from src.visualization.plotly_charts import plot_trends_line


def render_response_trends(df: pd.DataFrame) -> None:
    render_hero(
        badge="TIME-SERIES TRENDS",
        title="Survey Response Trends Over Time",
        subtitle="Track daily, weekly, and monthly submission activity, cumulative growth, and peak engagement windows strictly on filtered records.",
    )

    if df.empty or "timestamp" not in df.columns:
        st.warning("No valid timestamped data available under current filters.")
        return

    c_opt1, c_opt2 = st.columns([1.2, 1.0])
    with c_opt1:
        gran = st.radio("Time Granularity", ["Daily", "Weekly", "Monthly"], horizontal=True)
    with c_opt2:
        show_cum = st.toggle("Show Cumulative Submissions", value=False)

    freq_map = {"Daily": "D", "Weekly": "W", "Monthly": "ME"}
    trend_df = analyze_trends(df, freq=freq_map[gran])

    if trend_df.empty or trend_df["responses"].sum() == 0:
        st.warning("All timestamps are blank or invalid in the selected subset.")
        return

    valid_ts_total = int(trend_df["responses"].sum())
    missing_ts = int(len(df)) - valid_ts_total
    peak_row = trend_df.loc[trend_df["responses"].idxmax()]
    avg_per_period = round(float(trend_df["responses"].mean()), 2)

    render_note(f"Time-series uses n = {valid_ts_total} responses with valid timestamps ({missing_ts} missing/unparseable excluded).")

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Timestamped Responses", f"{valid_ts_total:,}", f"{len(trend_df)} {gran.lower()} periods", "primary")
    with k2:
        render_kpi_card(f"Avg / {gran[:-2] if gran.endswith('ly') else gran}", f"{avg_per_period}", "Filtered subset mean", "sky")
    with k3:
        render_kpi_card("Peak Period", str(peak_row["period_label"]), f"{int(peak_row['responses'])} submissions", "accent")
    with k4:
        first_d = str(trend_df["period_label"].iloc[0])
        last_d = str(trend_df["period_label"].iloc[-1])
        render_kpi_card("Active Span", f"{len(trend_df)} pts", f"{first_d} → {last_d}", "violet")

    st.plotly_chart(
        plot_trends_line(
            trend_df,
            f"{gran} Survey Submissions" + (" (Cumulative)" if show_cum else ""),
            show_cumulative=show_cum,
        ),
        use_container_width=True,
    )

    render_section_title(f"{gran} Trend Summary Table")
    st.dataframe(
        trend_df[["period_label", "responses", "cumulative_responses", "avg_satisfaction"]].rename(
            columns={
                "period_label": "Period",
                "responses": "Responses",
                "cumulative_responses": "Cumulative",
                "avg_satisfaction": "Avg Satisfaction (1–5)",
            }
        ),
        use_container_width=True,
        hide_index=True,
        height=310,
    )
