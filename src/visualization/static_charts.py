"""Publication-grade static Matplotlib, Seaborn & WordCloud chart generator.

Generates all required survey visualizations from actual cleaned data and saves
them to outputs/charts/ and images/graphs/.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from src.analysis.poll_analyzer import (
    analyze_group_comparison,
    analyze_multiple_select,
    analyze_rating,
    analyze_single_choice,
    analyze_trends,
    analyze_yes_no,
    build_question_response_summary,
)
from src.config import (
    CATEGORICAL_COLORS,
    CHARTS_DIR,
    GRAPHS_DIR,
    LIKERT_COLORS,
    PALETTE_ACCENT,
    PALETTE_PRIMARY,
    PALETTE_SECONDARY,
    TOOL_COLORS,
    YES_NO_COLORS,
)
from src.text_analysis.feedback_analyzer import (
    WORDCLOUD_AVAILABLE,
    extract_non_empty_comments,
    generate_wordcloud_object,
)


def _setup_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": "#CBD5E1",
            "axes.titleweight": "bold",
            "axes.titlesize": 13,
            "axes.labelsize": 11,
            "grid.color": "#E2E8F0",
            "grid.linestyle": "--",
            "grid.linewidth": 0.7,
            "font.family": "DejaVu Sans",
        }
    )


def generate_all_static_charts(
    df: pd.DataFrame,
    catalog_df: pd.DataFrame,
    output_dir: Path = CHARTS_DIR,
    graphs_dir: Path = GRAPHS_DIR,
) -> Dict[str, Path]:
    """Generate all 14 survey charts and save PNG files."""
    _setup_style()
    output_dir.mkdir(parents=True, exist_ok=True)
    graphs_dir.mkdir(parents=True, exist_ok=True)

    saved: Dict[str, Path] = {}

    def _save(fig: plt.Figure, filename: str, key: str) -> None:
        out_path = output_dir / filename
        fig.tight_layout()
        fig.savefig(out_path, dpi=180, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        # Copy to images/graphs/ for documentation & presentation use
        shutil.copy2(out_path, graphs_dir / filename)
        saved[key] = out_path

    # 1. Multiple-choice bar chart (Preferred Tool)
    mc = analyze_single_choice(df, "preferred_tool")
    if not mc["summary_df"].empty:
        s_df = mc["summary_df"]
        fig, ax = plt.subplots(figsize=(9, 5.2))
        colors = [TOOL_COLORS.get(o, CATEGORICAL_COLORS[i % len(CATEGORICAL_COLORS)]) for i, o in enumerate(s_df["option"])]
        bars = ax.bar(s_df["option"], s_df["count"], color=colors, edgecolor="white", linewidth=1.2)
        for bar, cnt, pct in zip(bars, s_df["count"], s_df["percentage"]):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max(s_df["count"]) * 0.02,
                    f"{int(cnt)}\n({pct:.1f}%)", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#1E293B")
        ax.set_ylim(0, s_df["count"].max() * 1.2)
        ax.set_title(f"Preferred Analytics Tool — Vote Counts & Share (n = {mc['valid_count']})", pad=14)
        ax.set_xlabel("Tool")
        ax.set_ylabel("Number of Votes")
        ax.grid(axis="x", visible=False)
        _save(fig, "01_multiple_choice_bar.png", "multiple_choice_bar")

    # 2. Option distribution pie/donut chart
    if not mc["summary_df"].empty:
        s_df = mc["summary_df"]
        fig, ax = plt.subplots(figsize=(7.6, 5.8))
        colors = [TOOL_COLORS.get(o, CATEGORICAL_COLORS[i % len(CATEGORICAL_COLORS)]) for i, o in enumerate(s_df["option"])]
        wedges, texts, autotexts = ax.pie(
            s_df["count"],
            labels=s_df["option"],
            autopct="%1.1f%%",
            startangle=140,
            colors=colors,
            pctdistance=0.76,
            wedgeprops=dict(width=0.52, edgecolor="white", linewidth=2),
            textprops=dict(fontsize=10.5, color="#1E293B"),
        )
        for at in autotexts:
            at.set_color("white")
            at.set_fontweight("bold")
            at.set_fontsize(9.5)
        ax.text(0, 0, f"n = {mc['valid_count']}\nValid Votes", ha="center", va="center", fontsize=11, fontweight="bold", color="#0F172A")
        ax.set_title("Option Percentage Distribution (Q1: Preferred Tool)", pad=14)
        _save(fig, "02_option_distribution_pie.png", "option_distribution_pie")

    # 3. Yes/No donut chart
    yn = analyze_yes_no(df, "overall_satisfied")
    if yn["valid_count"] > 0:
        fig, ax = plt.subplots(figsize=(7.0, 5.4))
        ydf = yn["summary_df"]
        colors = [YES_NO_COLORS[o] for o in ydf["option"]]
        wedges, texts, autotexts = ax.pie(
            ydf["count"],
            labels=[f"{o} ({int(c)})" for o, c in zip(ydf["option"], ydf["count"])],
            autopct="%1.1f%%",
            startangle=90,
            colors=colors,
            wedgeprops=dict(width=0.46, edgecolor="white", linewidth=3),
            pctdistance=0.77,
            textprops=dict(fontsize=11, fontweight="bold", color="#0F172A"),
        )
        for at in autotexts:
            at.set_color("white")
            at.set_fontsize(11)
            at.set_fontweight("bold")
        ax.text(0, 0, f"n = {yn['valid_count']}\nValid Responses", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#0F172A")
        ax.set_title("Overall Tool Satisfaction — Yes / No (Q3)", pad=14)
        _save(fig, "03_yes_no_donut.png", "yes_no_donut")

    # 4. Satisfaction rating histogram (Likert 1-5)
    sat = analyze_rating(df, "satisfaction_rating", 1, 5, is_likert=True)
    if sat["valid_count"] > 0:
        ddf = sat["distribution_df"]
        fig, ax = plt.subplots(figsize=(8.6, 5.0))
        bars = ax.bar(ddf["rating"].astype(str), ddf["count"], color=LIKERT_COLORS, edgecolor="white", linewidth=1.2, width=0.68)
        for bar, cnt, pct in zip(bars, ddf["count"], ddf["percentage"]):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + ddf["count"].max() * 0.02,
                    f"{int(cnt)} ({pct:.1f}%)", ha="center", va="bottom", fontsize=9.5, fontweight="bold")
        ax.set_ylim(0, ddf["count"].max() * 1.2)
        ax.set_xticks(range(len(ddf)))
        ax.set_xticklabels(["1\nVery Dissat.", "2\nDissatisfied", "3\nNeutral", "4\nSatisfied", "5\nVery Sat."])
        ax.set_title(f"Satisfaction Rating Distribution (Mean = {sat['mean']}/5, Median = {sat['median']}/5, n = {sat['valid_count']})", pad=14)
        ax.set_xlabel("Likert Rating Scale (1–5)")
        ax.set_ylabel("Frequency")
        ax.grid(axis="x", visible=False)
        _save(fig, "04_satisfaction_histogram.png", "satisfaction_histogram")

    # 5. Satisfaction rating boxplot by preferred tool
    if "satisfaction_rating" in df.columns and "preferred_tool" in df.columns:
        sub = df[["preferred_tool", "satisfaction_rating"]].copy()
        sub["satisfaction_rating"] = pd.to_numeric(sub["satisfaction_rating"], errors="coerce")
        sub = sub.dropna()
        if not sub.empty:
            fig, ax = plt.subplots(figsize=(9, 5.0))
            order = sub.groupby("preferred_tool")["satisfaction_rating"].mean().sort_values(ascending=False).index.tolist()
            pal = [TOOL_COLORS.get(o, PALETTE_PRIMARY) for o in order]
            sns.boxplot(data=sub, x="preferred_tool", y="satisfaction_rating", order=order, hue="preferred_tool", palette=pal, legend=False, ax=ax, width=0.55)
            ax.set_ylim(0.5, 5.5)
            ax.set_yticks([1, 2, 3, 4, 5])
            ax.set_title("Satisfaction Rating Spread by Preferred Tool", pad=14)
            ax.set_xlabel("Preferred Tool")
            ax.set_ylabel("Satisfaction Rating (1–5)")
            ax.grid(axis="x", visible=False)
            _save(fig, "05_satisfaction_boxplot.png", "satisfaction_boxplot")

    # 6. Region-wise comparison (grouped count bar)
    reg_comp = analyze_group_comparison(df, "region", "preferred_tool")
    if not reg_comp["crosstab_counts"].empty:
        fig, ax = plt.subplots(figsize=(10, 5.4))
        ct = reg_comp["crosstab_counts"]
        cols = ct.columns.tolist()
        colors = [TOOL_COLORS.get(c, CATEGORICAL_COLORS[i % len(CATEGORICAL_COLORS)]) for i, c in enumerate(cols)]
        ct.plot(kind="bar", ax=ax, color=colors, width=0.78, edgecolor="white")
        ax.set_title(f"Tool Preference by Region — Vote Counts (n = {reg_comp['valid_count']})", pad=14)
        ax.set_xlabel("Region")
        ax.set_ylabel("Number of Responses")
        ax.tick_params(axis="x", rotation=0)
        ax.legend(title="Tool", bbox_to_anchor=(1.02, 1), loc="upper left")
        ax.grid(axis="x", visible=False)
        _save(fig, "06_region_comparison.png", "region_comparison")

    # 7. Demographic comparison (study track vs preferred tool %)
    demo_comp = analyze_group_comparison(df, "study_track", "preferred_tool")
    if not demo_comp["crosstab_pct"].empty:
        fig, ax = plt.subplots(figsize=(10, 5.4))
        ct_pct = demo_comp["crosstab_pct"]
        cols = ct_pct.columns.tolist()
        colors = [TOOL_COLORS.get(c, CATEGORICAL_COLORS[i % len(CATEGORICAL_COLORS)]) for i, c in enumerate(cols)]
        ct_pct.plot(kind="bar", stacked=True, ax=ax, color=colors, width=0.72, edgecolor="white")
        ax.set_ylim(0, 105)
        ax.set_title(f"Tool Preference Share by Academic Track (n = {demo_comp['valid_count']})", pad=14)
        ax.set_xlabel("Study Track")
        ax.set_ylabel("Share within Track (%)")
        ax.tick_params(axis="x", rotation=18)
        ax.legend(title="Tool", bbox_to_anchor=(1.02, 1), loc="upper left")
        ax.grid(axis="x", visible=False)
        _save(fig, "07_demographic_comparison.png", "demographic_comparison")

    # 8. Stacked comparison chart (region-wise %)
    if not reg_comp["crosstab_pct"].empty:
        fig, ax = plt.subplots(figsize=(10, 5.3))
        ct_pct = reg_comp["crosstab_pct"]
        cols = ct_pct.columns.tolist()
        colors = [TOOL_COLORS.get(c, CATEGORICAL_COLORS[i % len(CATEGORICAL_COLORS)]) for i, c in enumerate(cols)]
        ct_pct.plot(kind="bar", stacked=True, ax=ax, color=colors, width=0.72, edgecolor="white")
        for i, idx_val in enumerate(ct_pct.index):
            cum = 0.0
            for c in cols:
                v = float(ct_pct.loc[idx_val, c])
                if v >= 9.5:
                    ax.text(i, cum + v / 2, f"{v:.0f}%", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
                cum += v
        ax.set_ylim(0, 105)
        ax.set_title("Regional Tool Preference Share — 100% Stacked Comparison", pad=14)
        ax.set_xlabel("Region")
        ax.set_ylabel("Percentage within Region (%)")
        ax.tick_params(axis="x", rotation=0)
        ax.legend(title="Tool", bbox_to_anchor=(1.02, 1), loc="upper left")
        ax.grid(axis="x", visible=False)
        _save(fig, "08_stacked_region_share.png", "stacked_region_share")

    # 9. Daily response trend
    daily = analyze_trends(df, freq="D")
    if not daily.empty:
        fig, ax = plt.subplots(figsize=(10.5, 4.8))
        ax.plot(daily["period"], daily["responses"], color=PALETTE_PRIMARY, linewidth=1.8, marker="o", markersize=3.5, label="Daily Responses")
        # 7-day rolling mean
        rolling = daily["responses"].rolling(7, min_periods=1).mean()
        ax.plot(daily["period"], rolling, color=PALETTE_SECONDARY, linewidth=2.4, linestyle="--", label="7-Day Moving Average")
        ax.fill_between(daily["period"], daily["responses"], alpha=0.10, color=PALETTE_PRIMARY)
        ax.set_title("Daily Survey Submissions & 7-Day Moving Average", pad=14)
        ax.set_xlabel("Date")
        ax.set_ylabel("Number of Responses")
        ax.tick_params(axis="x", rotation=25)
        ax.legend(loc="upper left")
        _save(fig, "09_daily_response_trend.png", "daily_response_trend")

    # 10. Monthly response trend
    monthly = analyze_trends(df, freq="ME")
    if not monthly.empty:
        fig, ax = plt.subplots(figsize=(8.5, 4.8))
        bars = ax.bar(monthly["period_label"], monthly["responses"], color=PALETTE_PRIMARY, width=0.58, edgecolor="white")
        for bar, cnt in zip(bars, monthly["responses"]):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + monthly["responses"].max() * 0.02,
                    f"{int(cnt)}", ha="center", va="bottom", fontsize=10, fontweight="bold")
        ax.set_ylim(0, monthly["responses"].max() * 1.18)
        ax.set_title("Monthly Survey Submissions", pad=14)
        ax.set_xlabel("Month")
        ax.set_ylabel("Responses")
        ax.grid(axis="x", visible=False)
        _save(fig, "10_monthly_response_trend.png", "monthly_response_trend")

    # 11. Feedback Word Cloud
    comments = extract_non_empty_comments(df, "feedback_text")
    if WORDCLOUD_AVAILABLE and not comments.empty:
        wc = generate_wordcloud_object(comments, width=1100, height=560, colormap="viridis")
        if wc is not None:
            fig, ax = plt.subplots(figsize=(10.5, 5.4))
            ax.imshow(wc, interpolation="bilinear")
            ax.axis("off")
            ax.set_title(f"Feedback Keyword Word Cloud (n = {len(comments)} non-empty comments; stopwords removed)", pad=12, fontsize=13, fontweight="bold")
            _save(fig, "11_feedback_wordcloud.png", "feedback_wordcloud")

    # 12. Feedback length comparison by satisfaction rating
    if "feedback_length" in df.columns and "satisfaction_rating" in df.columns:
        sub_fb = df[["satisfaction_rating", "feedback_length"]].copy()
        sub_fb["satisfaction_rating"] = pd.to_numeric(sub_fb["satisfaction_rating"], errors="coerce")
        sub_fb = sub_fb.dropna()
        # Exclude empty feedback (length == 0) so we compare actual comment lengths
        sub_fb = sub_fb[sub_fb["feedback_length"] > 0]
        if not sub_fb.empty:
            sub_fb["rating_int"] = sub_fb["satisfaction_rating"].round().astype(int)
            fig, ax = plt.subplots(figsize=(8.6, 5.0))
            sns.boxplot(data=sub_fb, x="rating_int", y="feedback_length", hue="rating_int", palette=LIKERT_COLORS, legend=False, ax=ax, width=0.58)
            ax.set_title("Open-Text Comment Length by Satisfaction Rating (Non-Empty Comments)", pad=14)
            ax.set_xlabel("Satisfaction Rating (1–5)")
            ax.set_ylabel("Feedback Character Length")
            ax.grid(axis="x", visible=False)
            _save(fig, "12_feedback_length_boxplot.png", "feedback_length_boxplot")

    # 13. Question response summary chart (completion rates)
    q_sum = build_question_response_summary(df, catalog_df)
    if not q_sum.empty:
        q_plot = q_sum.sort_values("completion_rate_pct", ascending=True)
        fig, ax = plt.subplots(figsize=(9.5, 5.0))
        labels = [f"{qid}: {qt.replace('_', ' ').title()}" for qid, qt in zip(q_plot["question_id"], q_plot["question_type"])]
        bars = ax.barh(labels, q_plot["completion_rate_pct"], color=PALETTE_ACCENT, edgecolor="white")
        for bar, pct, valid in zip(bars, q_plot["completion_rate_pct"], q_plot["valid_responses"]):
            ax.text(bar.get_width() + 1.2, bar.get_y() + bar.get_height() / 2,
                    f"{pct:.1f}% (n={int(valid)})", va="center", fontsize=9.5, fontweight="bold")
        ax.set_xlim(0, 119)
        ax.set_title("Response Completeness Summary Across All Survey Questions", pad=14)
        ax.set_xlabel("Valid Response Rate (%)")
        ax.grid(axis="y", visible=False)
        _save(fig, "13_question_response_summary.png", "question_response_summary")

    # 14. Multiple-select learning resources chart
    ms = analyze_multiple_select(df, "learning_resources")
    if not ms["summary_df"].empty:
        ms_df = ms["summary_df"].sort_values("pct_of_respondents", ascending=True)
        fig, ax = plt.subplots(figsize=(9.5, 5.2))
        bars = ax.barh(ms_df["option"], ms_df["pct_of_respondents"], color=PALETTE_SECONDARY, edgecolor="white")
        for bar, cnt, pct in zip(bars, ms_df["selections"], ms_df["pct_of_respondents"]):
            ax.text(bar.get_width() + 1.2, bar.get_y() + bar.get_height() / 2,
                    f"{int(cnt)} ({pct:.1f}% of resp.)", va="center", fontsize=9.2, fontweight="bold")
        ax.set_xlim(0, min(ms_df["pct_of_respondents"].max() * 1.32, 118))
        ax.set_title(
            f"Multiple-Select: Learning Resources Used\n(% of n = {ms['valid_respondents']} respondents; total selections = {ms['total_selections']}; sums > 100%)",
            pad=12, fontsize=12,
        )
        ax.set_xlabel("% of Valid Respondents Selecting Option")
        ax.grid(axis="y", visible=False)
        _save(fig, "14_multiple_select_resources.png", "multiple_select_resources")

    return saved
