"""Page 5 — Yes/No Response Analysis."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.ui_components import (
    render_hero,
    render_kpi_card,
    render_note,
    render_section_title,
)
from src.analysis.poll_analyzer import analyze_yes_no


def render_yes_no(df: pd.DataFrame, catalog_df: pd.DataFrame) -> None:
    """Render binary Yes/No analysis using valid responses as the denominator."""
    render_hero(
        badge="BINARY RESPONSE ANALYSIS",
        title="Yes/No Analysis",
        subtitle=(
            "Measure positive and negative responses with exact percentages. "
            "Missing and invalid answers are excluded from the valid-response denominator."
        ),
    )

    if df is None or df.empty:
        st.warning("No matching responses under the current filters.")
        return

    # Use the question catalog when available so uploaded datasets are supported too.
    yes_no_questions = []
    if (
        catalog_df is not None
        and not catalog_df.empty
        and {"question_type", "question_column"}.issubset(catalog_df.columns)
    ):
        subset = catalog_df[catalog_df["question_type"].astype(str).str.lower() == "yes_no"]
        for _, row in subset.iterrows():
            column = str(row["question_column"])
            if column in df.columns:
                qid = str(row.get("question_id", ""))
                question_text = str(row.get("question_text", column.replace("_", " ").title()))
                yes_no_questions.append((qid, column, question_text))

    # Fallback supports datasets that contain the conventional column but no catalog.
    if not yes_no_questions and "overall_satisfied" in df.columns:
        yes_no_questions.append(
            ("Q3", "overall_satisfied", "Overall satisfaction (Yes / No)")
        )

    if not yes_no_questions:
        st.info("No Yes/No question is available in the active dataset.")
        return

    if len(yes_no_questions) == 1:
        qid, qcol, qtext = yes_no_questions[0]
        st.markdown(f"**{qid} — {qtext}**" if qid else f"**{qtext}**")
    else:
        labels = [
            f"{qid} — {qtext}" if qid else qtext
            for qid, _, qtext in yes_no_questions
        ]
        selected = st.selectbox(
            "Select Yes/No Question",
            range(len(labels)),
            format_func=lambda index: labels[index],
        )
        qid, qcol, qtext = yes_no_questions[selected]

    result = analyze_yes_no(df, qcol)
    render_note(result["denominator_note"])

    if result["valid_count"] == 0:
        st.warning("No valid Yes/No responses are available for this question under the current filters.")
        return

    yes_pct = result["yes_pct"]
    no_pct = result["no_pct"]
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Valid Responses",
            f"{result['valid_count']:,}",
            f"{result['missing_count']:,} missing / invalid excluded",
            "primary",
        )
    with c2:
        render_kpi_card("Yes Responses", f"{result['yes_count']:,}", f"{yes_pct:.2f}% of valid responses", "accent")
    with c3:
        render_kpi_card("No Responses", f"{result['no_count']:,}", f"{no_pct:.2f}% of valid responses", "amber")
    with c4:
        render_kpi_card(
            "Positive Response Share",
            f"{yes_pct:.2f}%",
            f"Question {qid}" if qid else "Selected Yes/No question",
            "sky",
        )

    render_section_title("Response Distribution")
    chart_col, table_col = st.columns([1.05, 0.95])
    with chart_col:
        from src.visualization.plotly_charts import plot_yes_no_donut

        st.plotly_chart(
            plot_yes_no_donut(result["summary_df"], f"{qid}: {qtext}" if qid else qtext),
            use_container_width=True,
        )
    with table_col:
        st.markdown("**Exact Response Summary**")
        summary = result["summary_df"].copy()
        summary = summary.rename(
            columns={
                "option": "Response",
                "count": "Responses",
                "percentage": "Share (%)",
            }
        )
        st.dataframe(summary, use_container_width=True, hide_index=True)
        st.caption(
            f"Valid denominator: {result['valid_count']:,} of {result['total_rows']:,} total rows. "
            "Percentages may not include missing or invalid answers."
        )
