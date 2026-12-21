"""Export structured survey reports as Excel workbooks, CSV, Markdown, and HTML."""

from __future__ import annotations

import html
import io
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from src.analysis.poll_analyzer import (
    analyze_group_comparison,
    analyze_multiple_select,
    analyze_rating,
    analyze_rating_by_group,
    analyze_single_choice,
    analyze_trends,
    analyze_yes_no,
    build_question_response_summary,
    get_overview_kpis,
)
from src.config import AUTHOR_NAME, REPORTS_DIR, SURVEY_TITLE
from src.insights.insights_engine import generate_insights, insights_to_dataframe
from src.statistics.stats_engine import chi_square_association_test, kruskal_wallis_rating_test, proportion_ci_table
from src.text_analysis.feedback_analyzer import analyze_feedback


def build_excel_report_bytes(
    df: pd.DataFrame,
    catalog_df: pd.DataFrame,
    cleaning_report: Optional[Dict[str, Any]] = None,
) -> bytes:
    """Create a multi-sheet Excel analytical report in memory (no raw PII exported)."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        # 1. Overview KPI sheet
        kpis = get_overview_kpis(df, catalog_df)
        pd.DataFrame(
            [{"Metric": k.replace("_", " ").title(), "Value": v} for k, v in kpis.items()]
        ).to_excel(writer, sheet_name="Overview_KPIs", index=False)

        # 2. Question Summary
        q_sum = build_question_response_summary(df, catalog_df)
        if not q_sum.empty:
            q_sum.to_excel(writer, sheet_name="Question_Summary", index=False)

        # 3. Single-choice with 95% Wilson CIs
        if "preferred_tool" in df.columns:
            mc = analyze_single_choice(df, "preferred_tool")
            if not mc["summary_df"].empty:
                ci_df = proportion_ci_table(mc["summary_df"])
                ci_df.to_excel(writer, sheet_name="Q1_Multiple_Choice", index=False)

        # 4. Multiple-select
        if "learning_resources" in df.columns:
            ms = analyze_multiple_select(df, "learning_resources")
            if not ms["summary_df"].empty:
                ms["summary_df"].to_excel(writer, sheet_name="Q2_Multiple_Select", index=False)

        # 5. Yes/No
        if "overall_satisfied" in df.columns:
            yn = analyze_yes_no(df, "overall_satisfied")
            if not yn["summary_df"].empty:
                yn["summary_df"].to_excel(writer, sheet_name="Q3_Yes_No", index=False)

        # 6. Satisfaction rating
        if "satisfaction_rating" in df.columns:
            sat = analyze_rating(df, "satisfaction_rating", 1, 5, is_likert=True)
            if not sat["distribution_df"].empty:
                sat["distribution_df"].to_excel(writer, sheet_name="Q4_Satisfaction", index=False)

        # 7. Regional comparison
        reg = analyze_group_comparison(df, "region", "preferred_tool")
        if not reg["crosstab_pct"].empty:
            reg["crosstab_pct"].to_excel(writer, sheet_name="Regional_Pct")

        reg_sat, _ = analyze_rating_by_group(df, "region", "satisfaction_rating")
        if not reg_sat.empty:
            reg_sat.to_excel(writer, sheet_name="Regional_Ratings", index=False)

        # 8. Trends
        weekly = analyze_trends(df, freq="W")
        if not weekly.empty:
            weekly.to_excel(writer, sheet_name="Weekly_Trends", index=False)

        # 9. Text feedback top keywords
        if "feedback_text" in df.columns:
            fb = analyze_feedback(df, "feedback_text")
            if not fb["top_words_df"].empty:
                fb["top_words_df"].to_excel(writer, sheet_name="Feedback_Keywords", index=False)
            if not fb["sentiment_summary_df"].empty:
                fb["sentiment_summary_df"].to_excel(writer, sheet_name="Sentiment_Heuristic", index=False)

        # 10. Insights
        ins_df = insights_to_dataframe(generate_insights(df))
        if not ins_df.empty:
            ins_df.to_excel(writer, sheet_name="Insights", index=False)

        # 11. Cleaning summary (if available)
        if cleaning_report:
            clean_meta = [
                {"Metric": k.replace("_", " ").title(), "Value": v}
                for k, v in cleaning_report.items()
                if not isinstance(v, (list, dict))
            ]
            pd.DataFrame(clean_meta).to_excel(writer, sheet_name="Cleaning_Summary", index=False)

    return buf.getvalue()


def build_markdown_report(
    df: pd.DataFrame,
    catalog_df: pd.DataFrame,
    cleaning_report: Optional[Dict[str, Any]] = None,
) -> str:
    """Generate a clean, reproducible Markdown analytical summary report."""
    kpis = get_overview_kpis(df, catalog_df)
    insights = generate_insights(df)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    lines: List[str] = [
        "# Poll Results Visualizer — Analytical Summary Report",
        "",
        f"- **Survey:** {SURVEY_TITLE}",
        f"- **Generated:** {now_str}",
        f"- **Developed by:** {AUTHOR_NAME}",
        "- **Data Notice:** Demonstration uses clearly labeled synthetic survey responses (zero real PII).",
        "",
        "## 1. Key Metrics Overview",
        "",
        "| Metric | Value |",
        "| --- | --- |",
        f"| Total Respondents (filtered) | {kpis['total_respondents']} |",
        f"| Total Valid Question Responses | {kpis['total_valid_responses']} |",
        f"| Number of Questions | {kpis['num_questions']} |",
        f"| Most Popular Tool (Q1) | {kpis['most_popular_option']} ({kpis['most_popular_pct']}%) |",
        f"| Overall Satisfied 'Yes' Share (Q3) | {kpis['yes_pct']}% |" if kpis["yes_pct"] is not None else "| Overall Satisfied 'Yes' Share (Q3) | N/A |",
        f"| Average Satisfaction Rating (Q4, 1–5) | {kpis['avg_satisfaction']} (Median: {kpis['median_satisfaction']}) |" if kpis["avg_satisfaction"] is not None else "| Average Satisfaction Rating (Q4, 1–5) | N/A |",
        f"| Average Recommendation (Q5, 0–10) | {kpis['avg_recommendation']} |" if kpis["avg_recommendation"] is not None else "| Average Recommendation (Q5, 0–10) | N/A |",
        f"| Non-Empty Open-Text Comments (Q6) | {kpis['feedback_count']} |",
        f"| Submission Date Range | {kpis['response_date_range']} |",
        "",
    ]

    if cleaning_report:
        lines.extend(
            [
                "## 2. Data Cleaning Summary",
                "",
                f"- Raw rows loaded: **{cleaning_report.get('raw_rows', 0)}**",
                f"- Duplicate rows removed: **{cleaning_report.get('duplicates_removed', 0)}**",
                f"- Cells standardized (whitespace/casing/aliases): **{cleaning_report.get('standardized_cells', 0)}**",
                f"- Invalid/out-of-range ratings flagged & set to missing: **{cleaning_report.get('invalid_ratings_flagged', 0)}**",
                f"- Invalid timestamps flagged: **{cleaning_report.get('invalid_timestamps_flagged', 0)}**",
                f"- Final cleaned respondent records: **{cleaning_report.get('cleaned_rows', 0)}**",
                "",
            ]
        )

    if "preferred_tool" in df.columns:
        mc = analyze_single_choice(df, "preferred_tool")
        ci_df = proportion_ci_table(mc["summary_df"])
        lines.extend(["## 3. Single-Choice Results (Q1: Preferred Tool)", "", mc["denominator_note"], ""])
        lines.append("| Option | Votes | Share (%) | 95% Wilson CI |")
        lines.append("| --- | ---: | ---: | --- |")
        for _, r in ci_df.iterrows():
            lines.append(f"| {r['option']} | {int(r['count'])} | {r['percentage']:.2f}% | [{r['ci_95_lower']:.1f}%, {r['ci_95_upper']:.1f}%] |")
        lines.append("")

    if "learning_resources" in df.columns:
        ms = analyze_multiple_select(df, "learning_resources")
        lines.extend(["## 4. Multiple-Select Results (Q2: Learning Resources)", "", ms["denominator_note"], ""])
        lines.append("| Resource | Selections | % of Respondents | % of All Selections |")
        lines.append("| --- | ---: | ---: | ---: |")
        for _, r in ms["summary_df"].iterrows():
            lines.append(f"| {r['option']} | {int(r['selections'])} | {r['pct_of_respondents']:.2f}% | {r['pct_of_selections']:.2f}% |")
        lines.append("")

    # Statistical tests
    chi_res = chi_square_association_test(df, "study_track", "preferred_tool")
    kw_res = kruskal_wallis_rating_test(df, "region", "satisfaction_rating")
    lines.extend(["## 5. Statistical Association & Group Tests", ""])
    lines.append(f"- **{chi_res['test_name']} ({chi_res['variables']}):** {chi_res['interpretation']}")
    lines.append(f"- **{kw_res['test_name']} ({kw_res['variables']}):** {kw_res['interpretation']}")
    lines.append(f"- *Caution:* {chi_res['limitation_note']}")
    lines.append("")

    # Insights
    lines.extend(["## 6. Generated Insights", ""])
    for i, ins in enumerate(insights, 1):
        lines.extend(
            [
                f"### {i}. {ins['title']}",
                f"- **Value:** {ins['actual_value']} (n = {ins['valid_n']})",
                f"- **Finding:** {ins['finding']}",
                f"- **Interpretation:** {ins['interpretation']}",
                f"- **Possible Explanation:** {ins['possible_explanation']}",
                f"- **Recommendation:** {ins['recommendation']}",
                f"- **Context:** *{ins['context']}*",
                "",
            ]
        )

    lines.extend(
        [
            "## 7. Limitations & Privacy Safeguards",
            "",
            "- Synthetic demonstration data does not represent any real student cohort or public electorate.",
            "- Correlation and statistical association do not prove causation.",
            "- No names, emails, or phone numbers are collected or exported; anonymous IDs only.",
            "- Small aggregate groups (n < 5) are suppressed to reduce re-identification risk.",
            "",
            f"---",
            f"*Report generated by Poll Results Visualizer — Developed by {AUTHOR_NAME}*",
        ]
    )
    return "\n".join(lines)


def build_html_report(
    df: pd.DataFrame,
    catalog_df: pd.DataFrame,
    cleaning_report: Optional[Dict[str, Any]] = None,
) -> str:
    """Generate a clean, standalone self-contained HTML analytical report."""
    kpis = get_overview_kpis(df, catalog_df)
    insights = generate_insights(df)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    insight_cards = []
    for ins in insights:
        insight_cards.append(
            f"""
            <div class="card">
              <div class="badge">{html.escape(ins['category'])}</div>
              <h3>{html.escape(ins['title'])}</h3>
              <p class="val">{html.escape(str(ins['actual_value']))} <span class="muted">(n = {ins['valid_n']})</span></p>
              <p><strong>Finding:</strong> {html.escape(ins['finding'])}</p>
              <p><strong>Interpretation:</strong> {html.escape(ins['interpretation'])}</p>
              <p><strong>Recommendation:</strong> {html.escape(ins['recommendation'])}</p>
              <p class="muted small">{html.escape(ins['context'])}</p>
            </div>
            """
        )

    mc_rows = ""
    if "preferred_tool" in df.columns:
        mc = analyze_single_choice(df, "preferred_tool")
        ci_df = proportion_ci_table(mc["summary_df"])
        for _, r in ci_df.iterrows():
            mc_rows += (
                f"<tr><td>{html.escape(str(r['option']))}</td><td>{int(r['count'])}</td>"
                f"<td>{r['percentage']:.2f}%</td><td>[{r['ci_95_lower']:.1f}%, {r['ci_95_upper']:.1f}%]</td></tr>"
            )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Poll Results Visualizer — Analytical Report</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background:#f8fafc; color:#0f172a; margin:0; padding:32px; line-height:1.5; }}
  .container {{ max-width: 980px; margin: 0 auto; }}
  .hero {{ background: linear-gradient(135deg, #312e81, #3730a3 60%, #0284c7); color:#fff; padding:28px 32px; border-radius:14px; margin-bottom:24px; }}
  .hero h1 {{ margin:0 0 6px; font-size:26px; }}
  .hero p {{ margin:2px 0; opacity:0.92; font-size:14px; }}
  .kpi-grid {{ display:grid; grid-template-columns: repeat(4, 1fr); gap:14px; margin-bottom:24px; }}
  .kpi {{ background:#fff; border:1px solid #e2e8f0; border-radius:10px; padding:16px; }}
  .kpi .lbl {{ font-size:12px; color:#64748b; text-transform:uppercase; letter-spacing:.04em; }}
  .kpi .num {{ font-size:22px; font-weight:700; color:#3730a3; margin-top:4px; }}
  .card {{ background:#fff; border:1px solid #e2e8f0; border-radius:10px; padding:18px 20px; margin-bottom:14px; }}
  .badge {{ display:inline-block; font-size:11px; font-weight:600; color:#3730a3; background:#eef2ff; padding:3px 9px; border-radius:999px; margin-bottom:6px; }}
  h2 {{ font-size:18px; margin:24px 0 12px; color:#1e293b; border-bottom:2px solid #e2e8f0; padding-bottom:6px; }}
  h3 {{ margin:4px 0 8px; font-size:16px; }}
  .val {{ font-weight:700; color:#0f766e; margin:4px 0 10px; }}
  .muted {{ color:#64748b; }}
  .small {{ font-size:12px; }}
  table {{ width:100%; border-collapse:collapse; background:#fff; border-radius:10px; overflow:hidden; border:1px solid #e2e8f0; }}
  th, td {{ padding:10px 14px; text-align:left; border-bottom:1px solid #e2e8f0; font-size:14px; }}
  th {{ background:#f1f5f9; font-weight:600; }}
  footer {{ margin-top:28px; text-align:center; font-size:12px; color:#64748b; }}
</style>
</head>
<body>
<div class="container">
  <div class="hero">
    <h1>Poll Results Visualizer — Analytical Summary Report</h1>
    <p>{html.escape(SURVEY_TITLE)}</p>
    <p>Generated: {html.escape(now_str)} &bull; Developed by {html.escape(AUTHOR_NAME)}</p>
  </div>
  <div class="kpi-grid">
    <div class="kpi"><div class="lbl">Respondents</div><div class="num">{kpis['total_respondents']}</div></div>
    <div class="kpi"><div class="lbl">Valid Responses</div><div class="num">{kpis['total_valid_responses']}</div></div>
    <div class="kpi"><div class="lbl">Top Tool (Q1)</div><div class="num">{html.escape(str(kpis['most_popular_option']))}</div></div>
    <div class="kpi"><div class="lbl">Avg Satisfaction</div><div class="num">{kpis['avg_satisfaction']} / 5</div></div>
  </div>
  <h2>Q1: Preferred Tool Summary (with 95% Wilson CI)</h2>
  <table>
    <thead><tr><th>Option</th><th>Votes</th><th>Share (%)</th><th>95% Wilson CI</th></tr></thead>
    <tbody>{mc_rows}</tbody>
  </table>
  <h2>Key Analytical Insights</h2>
  {''.join(insight_cards)}
  <footer>Developed by {html.escape(AUTHOR_NAME)} &bull; Synthetic demonstration data — no real PII collected.</footer>
</div>
</body>
</html>"""


def save_all_reports(
    df: pd.DataFrame,
    catalog_df: pd.DataFrame,
    cleaning_report: Optional[Dict[str, Any]] = None,
    output_dir: Path = REPORTS_DIR,
) -> Dict[str, Path]:
    """Write Excel, Markdown, HTML, and key CSV summaries to outputs/reports/."""
    output_dir.mkdir(parents=True, exist_ok=True)
    saved: Dict[str, Path] = {}

    excel_path = output_dir / "poll_analytical_report.xlsx"
    excel_path.write_bytes(build_excel_report_bytes(df, catalog_df, cleaning_report))
    saved["excel_report"] = excel_path

    md_path = output_dir / "poll_analytical_report.md"
    md_path.write_text(build_markdown_report(df, catalog_df, cleaning_report), encoding="utf-8")
    saved["markdown_report"] = md_path

    html_path = output_dir / "poll_analytical_report.html"
    html_path.write_text(build_html_report(df, catalog_df, cleaning_report), encoding="utf-8")
    saved["html_report"] = html_path

    ins_path = output_dir / "generated_insights.csv"
    insights_to_dataframe(generate_insights(df)).to_csv(ins_path, index=False)
    saved["insights_csv"] = ins_path

    q_sum_path = output_dir / "question_summary.csv"
    build_question_response_summary(df, catalog_df).to_csv(q_sum_path, index=False)
    saved["question_summary_csv"] = q_sum_path

    return saved
