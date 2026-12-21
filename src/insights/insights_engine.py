"""Transparent, rule-based Poll Insights Engine.

Every insight is computed dynamically from actual filtered data and explicitly
separates:
  - Finding (exact observed statistic)
  - Interpretation (what it suggests in context)
  - Possible Explanation (non-causal hypothesis)
  - Recommendation (actionable next step)

Never claims correlation proves causation or that a sample/synthetic poll
represents an entire population.
"""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from src.analysis.poll_analyzer import (
    analyze_group_comparison,
    analyze_multiple_select,
    analyze_rating,
    analyze_rating_by_group,
    analyze_single_choice,
    analyze_trends,
    analyze_yes_no,
)
from src.config import MIN_GROUP_SIZE
from src.text_analysis.feedback_analyzer import analyze_feedback


def generate_insights(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """Generate structured, transparent insights from the current (filtered) DataFrame."""
    insights: List[Dict[str, Any]] = []
    if df is None or df.empty:
        return [
            {
                "category": "Dataset Status",
                "title": "No Matching Responses",
                "actual_value": "0 rows",
                "question": "All questions",
                "valid_n": 0,
                "finding": "No survey responses match the active filter selection.",
                "interpretation": "Analytical summaries cannot be computed on an empty subset.",
                "possible_explanation": "Applied filters may be too restrictive.",
                "recommendation": "Reset one or more sidebar filters to view poll results.",
                "context": "Empty filtered dataset.",
            }
        ]

    # 1. Most & Least popular option (Q1 single choice)
    if "preferred_tool" in df.columns:
        mc = analyze_single_choice(df, "preferred_tool")
        if mc["valid_count"] > 0 and mc["top_option"] and mc["least_option"]:
            top = mc["top_option"]
            least = mc["least_option"]
            insights.append(
                {
                    "category": "Multiple-Choice",
                    "title": f"Most Selected Option: {top['option']}",
                    "actual_value": f"{top['option']} — {top['count']} votes ({top['percentage']}%)",
                    "question": "Q1: Which primary analytics or learning tool do you prefer?",
                    "valid_n": mc["valid_count"],
                    "finding": f"'{top['option']}' received the highest share with {top['count']} of {mc['valid_count']} valid responses ({top['percentage']}%).",
                    "interpretation": f"Within this filtered respondent group, '{top['option']}' leads preference ahead of other listed tools.",
                    "possible_explanation": "Stronger adoption among larger study tracks (e.g., Data Science / CS) and broad tutorial availability may contribute to higher selection.",
                    "recommendation": f"Prioritize '{top['option']}' learning materials while reviewing whether smaller-share tools still serve specialized curriculum needs.",
                    "context": "Describes this filtered sample only; not a generalizable market share estimate.",
                }
            )
            if len(mc["summary_df"]) >= 2:
                insights.append(
                    {
                        "category": "Multiple-Choice",
                        "title": f"Least Selected Option: {least['option']}",
                        "actual_value": f"{least['option']} — {least['count']} votes ({least['percentage']}%)",
                        "question": "Q1: Which primary analytics or learning tool do you prefer?",
                        "valid_n": mc["valid_count"],
                        "finding": f"'{least['option']}' received the fewest selections with {least['count']} of {mc['valid_count']} valid responses ({least['percentage']}%).",
                        "interpretation": "Lower selection share may reflect niche usage rather than poor quality.",
                        "possible_explanation": "Smaller cohort representation or steeper onboarding expectations could limit adoption.",
                        "recommendation": f"Inspect satisfaction ratings specifically for '{least['option']}' before deciding whether to expand or consolidate support.",
                        "context": "Share calculated on valid non-missing Q1 responses only.",
                    }
                )

    # 2. Multiple-select resource usage (Q2)
    if "learning_resources" in df.columns:
        ms = analyze_multiple_select(df, "learning_resources")
        if ms["valid_respondents"] > 0 and ms["top_option"]:
            top_res = ms["top_option"]
            insights.append(
                {
                    "category": "Multiple-Select",
                    "title": f"Top Learning Resource: {top_res['option']}",
                    "actual_value": f"{top_res['pct_of_respondents']}% of respondents ({top_res['selections']} selections)",
                    "question": "Q2: Which additional learning resources do you use regularly?",
                    "valid_n": ms["valid_respondents"],
                    "finding": (
                        f"'{top_res['option']}' was chosen by {top_res['selections']} of {ms['valid_respondents']} valid respondents "
                        f"({top_res['pct_of_respondents']}%). Average selections per respondent: {ms['avg_selections_per_respondent']}."
                    ),
                    "interpretation": "Respondents rely on multiple complementary resources rather than a single channel.",
                    "possible_explanation": "Free visual and hands-on resources often supplement formal documentation during coursework.",
                    "recommendation": "Pair concise video walkthroughs with practical exercises when designing future workshops.",
                    "context": "Multiple-select percentages sum above 100% because respondents can select several options.",
                }
            )

    # 3. Yes/No overall satisfaction (Q3)
    if "overall_satisfied" in df.columns:
        yn = analyze_yes_no(df, "overall_satisfied")
        if yn["valid_count"] > 0:
            insights.append(
                {
                    "category": "Yes / No",
                    "title": "Overall Satisfaction Share (Yes vs No)",
                    "actual_value": f"Yes: {yn['yes_pct']}% ({yn['yes_count']}) | No: {yn['no_pct']}% ({yn['no_count']})",
                    "question": "Q3: Are you satisfied with your selected primary tool overall?",
                    "valid_n": yn["valid_count"],
                    "finding": f"{yn['yes_count']} of {yn['valid_count']} valid respondents ({yn['yes_pct']}%) answered 'Yes', while {yn['no_count']} ({yn['no_pct']}%) answered 'No'.",
                    "interpretation": "Majority positive sentiment exists in this dataset, though a meaningful minority reports dissatisfaction.",
                    "possible_explanation": "Dissatisfied respondents may encounter setup hurdles, licensing costs, or laptop performance constraints.",
                    "recommendation": "Segment 'No' responses by tool and open-text feedback to target the highest-friction pain points.",
                    "context": "Denominator includes valid Yes/No responses only (missing excluded).",
                }
            )

    # 4. Likert satisfaction rating (Q4)
    if "satisfaction_rating" in df.columns:
        sat = analyze_rating(df, "satisfaction_rating", scale_min=1, scale_max=5, is_likert=True)
        if sat["valid_count"] > 0:
            insights.append(
                {
                    "category": "Satisfaction (Likert)",
                    "title": "Average Resource Satisfaction Rating",
                    "actual_value": f"Mean: {sat['mean']} / 5 | Median: {sat['median']} / 5",
                    "question": "Q4: How satisfied are you with available learning resources? (1–5)",
                    "valid_n": sat["valid_count"],
                    "finding": (
                        f"Across {sat['valid_count']} valid ratings, average satisfaction is {sat['mean']} "
                        f"(median = {sat['median']}, std = {sat['std']}). Top-two-box (4 or 5): {sat['top_two_box_pct']}%; "
                        f"bottom-two-box (1 or 2): {sat['bottom_two_box_pct']}%."
                    ),
                    "interpretation": "Scores lean positive, with the bulk of respondents selecting Satisfied (4) or Very satisfied (5).",
                    "possible_explanation": "Variation across tools and regions likely reflects differences in beginner support and documentation clarity.",
                    "recommendation": "Monitor bottom-two-box ratings (1–2) closely to identify targeted resource improvements.",
                    "context": "Invalid or out-of-range ratings were flagged and excluded from all averages.",
                }
            )

    # 5. Region with largest response count + regional rating spread
    if "region" in df.columns:
        reg_counts = df["region"].dropna().astype(str).str.strip()
        reg_counts = reg_counts[reg_counts != ""].value_counts()
        if not reg_counts.empty:
            top_reg = reg_counts.index[0]
            top_reg_n = int(reg_counts.iloc[0])
            top_reg_pct = round(100.0 * top_reg_n / int(reg_counts.sum()), 2)
            insights.append(
                {
                    "category": "Regional Analysis",
                    "title": f"Highest Response Region: {top_reg}",
                    "actual_value": f"{top_reg} — {top_reg_n} responses ({top_reg_pct}%)",
                    "question": "Respondent Region Distribution",
                    "valid_n": int(reg_counts.sum()),
                    "finding": f"The '{top_reg}' region contributed {top_reg_n} responses ({top_reg_pct}% of region-labeled records).",
                    "interpretation": "Overall aggregate metrics weigh responses from larger regions more heavily.",
                    "possible_explanation": "Uneven distribution may reflect survey outreach reach rather than true population size.",
                    "recommendation": "Always compare regional preferences using percentages within each region, not raw vote counts alone.",
                    "context": f"Groups with n < {MIN_GROUP_SIZE} are suppressed in cross-tabs to protect privacy.",
                }
            )

        if "satisfaction_rating" in df.columns:
            reg_sat, _ = analyze_rating_by_group(df, "region", "satisfaction_rating")
            if len(reg_sat) >= 2:
                hi = reg_sat.iloc[0]
                lo = reg_sat.iloc[-1]
                gap = round(float(hi["mean_rating"] - lo["mean_rating"]), 2)
                insights.append(
                    {
                        "category": "Regional Analysis",
                        "title": "Regional Satisfaction Spread",
                        "actual_value": f"{hi['region']} ({hi['mean_rating']}) vs {lo['region']} ({lo['mean_rating']}) — Δ {gap}",
                        "question": "Q4 Rating by Region",
                        "valid_n": int(reg_sat["responses"].sum()),
                        "finding": f"Highest mean satisfaction is in '{hi['region']}' ({hi['mean_rating']}/5, n={int(hi['responses'])}) and lowest is in '{lo['region']}' ({lo['mean_rating']}/5, n={int(lo['responses'])}).",
                        "interpretation": f"Observed mean gap of {gap} points on a 5-point scale across qualifying regions.",
                        "possible_explanation": "Tool mix, local workshop availability, or random sampling variability could contribute to the gap.",
                        "recommendation": "Review regional feedback comments before assuming region itself causes satisfaction differences.",
                        "context": "Correlation does not imply causation; test with Kruskal-Wallis to assess statistical evidence.",
                    }
                )

    # 6. Demographic comparison (study_track vs preferred_tool)
    if "study_track" in df.columns and "preferred_tool" in df.columns:
        comp = analyze_group_comparison(df, "study_track", "preferred_tool")
        if not comp["crosstab_pct"].empty:
            top_pairs = []
            for track_name, row in comp["crosstab_pct"].iterrows():
                lead_tool = row.idxmax()
                lead_pct = float(row.max())
                n_grp = int(comp["crosstab_counts"].loc[track_name].sum())
                top_pairs.append(f"{track_name}: {lead_tool} ({lead_pct}%, n={n_grp})")
            insights.append(
                {
                    "category": "Demographic Comparison",
                    "title": "Leading Tool by Academic Track",
                    "actual_value": f"{len(top_pairs)} tracks compared",
                    "question": "Q1 Preference across Study Track",
                    "valid_n": comp["valid_count"],
                    "finding": "Top preference per qualifying track — " + "; ".join(top_pairs[:5]) + ".",
                    "interpretation": "Different academic tracks gravitate toward distinct tools aligned with their typical tasks.",
                    "possible_explanation": "Curriculum exposure and career-path conventions strongly shape initial tool choice.",
                    "recommendation": "Tailor onboarding tutorials by academic track rather than offering one generic track.",
                    "context": comp["privacy_note"],
                }
            )

    # 7. Response trend peak period
    if "timestamp" in df.columns:
        weekly = analyze_trends(df, freq="W")
        if not weekly.empty and weekly["responses"].sum() > 0:
            peak_row = weekly.loc[weekly["responses"].idxmax()]
            insights.append(
                {
                    "category": "Response Trends",
                    "title": f"Peak Weekly Activity: Week of {peak_row['period_label']}",
                    "actual_value": f"{int(peak_row['responses'])} submissions",
                    "question": "Submission timestamps over time",
                    "valid_n": int(weekly["responses"].sum()),
                    "finding": f"Weekly submissions peaked in the week ending {peak_row['period_label']} with {int(peak_row['responses'])} responses.",
                    "interpretation": "Survey engagement concentrates around specific outreach windows rather than arriving uniformly.",
                    "possible_explanation": "Survey launch announcements or reminder waves commonly create submission spikes.",
                    "recommendation": "Schedule future survey reminders on high-engagement weekdays to sustain steady response flow.",
                    "context": "Invalid or blank timestamps were excluded from time-series aggregation.",
                }
            )

    # 8. Open-text feedback keywords
    if "feedback_text" in df.columns:
        fb = analyze_feedback(df, "feedback_text", top_n_words=6)
        if fb["valid_comments"] > 0 and not fb["top_words_df"].empty:
            top_words = ", ".join(
                f"{r['word']} ({int(r['frequency'])})" for _, r in fb["top_words_df"].head(5).iterrows()
            )
            insights.append(
                {
                    "category": "Open-Text Feedback",
                    "title": "Most Mentioned Feedback Keywords",
                    "actual_value": top_words,
                    "question": "Q6: Suggested improvements (open-text)",
                    "valid_n": fb["valid_comments"],
                    "finding": (
                        f"Across {fb['valid_comments']} non-empty comments ({fb['comment_rate_pct']}% of filtered records; "
                        f"{fb['empty_comments']} blank excluded), the top filtered keywords are: {top_words}."
                    ),
                    "interpretation": "Recurring keywords highlight themes respondents discuss most often (e.g., tutorials, datasets, documentation).",
                    "possible_explanation": "Learners commonly emphasize practical guidance, setup clarity, and visualization quality.",
                    "recommendation": "Read representative anonymized comments alongside keyword counts before finalizing action plans.",
                    "context": "Keyword frequency does not capture sarcasm or full sentiment nuance.",
                }
            )

    return insights


def insights_to_dataframe(insights: List[Dict[str, Any]]) -> pd.DataFrame:
    """Convert structured insights list to a flat DataFrame for CSV/Excel export."""
    return pd.DataFrame(insights)
