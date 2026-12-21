"""Reusable survey and poll aggregation & exploratory analysis engine.

Counting rules (strictly enforced):
  - Single-choice: percentage denominator = valid respondents who answered that question.
  - Yes/No: percentage denominator = valid Yes + No responses only.
  - Likert / Numeric rating: mean, median, std, min, max, distribution over valid numeric answers.
  - Multiple-select: reports BOTH total valid respondents AND total option selections.
    Option % = (option selections / valid respondents answering question) * 100.
    Total % may exceed 100% because respondents can select multiple options.
  - Missing values never silently enter any denominator.
  - Aggregate regional/demographic comparisons suppress groups with n < min_group_size
    to reduce disclosure risk.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from src.config import LIKERT_LABELS, MIN_GROUP_SIZE


def get_overview_kpis(df: pd.DataFrame, catalog_df: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
    """Compute top-level KPI summary strictly from the provided (filtered) DataFrame."""
    if df is None or df.empty:
        return {
            "total_respondents": 0,
            "total_valid_responses": 0,
            "num_questions": 0,
            "avg_satisfaction": None,
            "median_satisfaction": None,
            "avg_recommendation": None,
            "yes_pct": None,
            "most_popular_option": "N/A",
            "most_popular_pct": 0.0,
            "feedback_count": 0,
            "response_date_range": "N/A",
        }

    total_respondents = int(df["respondent_id"].nunique()) if "respondent_id" in df.columns else int(len(df))

    meta_cols = {
        "poll_id", "respondent_id", "timestamp", "age_group", "region", "study_track",
        "date", "week", "month", "day_of_week", "feedback_length", "feedback_word_count",
    }
    if catalog_df is not None and not catalog_df.empty:
        q_cols = [c for c in catalog_df["question_column"].tolist() if c in df.columns]
    else:
        q_cols = [c for c in df.columns if c not in meta_cols]

    total_valid_responses = int(sum(df[c].notna().sum() for c in q_cols))

    avg_sat = None
    med_sat = None
    if "satisfaction_rating" in df.columns:
        sat_vals = pd.to_numeric(df["satisfaction_rating"], errors="coerce").dropna()
        if not sat_vals.empty:
            avg_sat = round(float(sat_vals.mean()), 2)
            med_sat = round(float(sat_vals.median()), 2)

    avg_rec = None
    if "recommendation_score" in df.columns:
        rec_vals = pd.to_numeric(df["recommendation_score"], errors="coerce").dropna()
        if not rec_vals.empty:
            avg_rec = round(float(rec_vals.mean()), 2)

    yes_pct = None
    if "overall_satisfied" in df.columns:
        yn = analyze_yes_no(df, "overall_satisfied")
        if yn["valid_count"] > 0:
            yes_pct = yn["yes_pct"]

    most_pop = "N/A"
    most_pop_pct = 0.0
    if "preferred_tool" in df.columns:
        mc = analyze_single_choice(df, "preferred_tool")
        if mc["valid_count"] > 0 and mc["top_option"]:
            most_pop = mc["top_option"]["option"]
            most_pop_pct = mc["top_option"]["percentage"]

    fb_count = 0
    if "feedback_text" in df.columns:
        fb_count = int(df["feedback_text"].dropna().astype(str).str.strip().ne("").sum())

    date_range = "N/A"
    if "timestamp" in df.columns:
        ts = pd.to_datetime(df["timestamp"], errors="coerce").dropna()
        if not ts.empty:
            date_range = f"{ts.min().strftime('%Y-%m-%d')} to {ts.max().strftime('%Y-%m-%d')}"

    return {
        "total_respondents": total_respondents,
        "total_valid_responses": total_valid_responses,
        "num_questions": len(q_cols),
        "avg_satisfaction": avg_sat,
        "median_satisfaction": med_sat,
        "avg_recommendation": avg_rec,
        "yes_pct": yes_pct,
        "most_popular_option": most_pop,
        "most_popular_pct": most_pop_pct,
        "feedback_count": fb_count,
        "response_date_range": date_range,
    }


def analyze_single_choice(df: pd.DataFrame, column: str) -> Dict[str, Any]:
    """Analyze a single-choice categorical question with exact valid denominator."""
    if df is None or df.empty or column not in df.columns:
        return {
            "column": column,
            "question_type": "single_choice",
            "total_rows": 0,
            "valid_count": 0,
            "missing_count": 0,
            "summary_df": pd.DataFrame(columns=["option", "count", "percentage", "valid_denominator"]),
            "top_option": None,
            "least_option": None,
            "denominator_note": "No valid responses available.",
        }

    total_rows = int(len(df))
    valid_series = df[column].dropna().astype(str).str.strip()
    valid_series = valid_series[valid_series != ""]
    valid_count = int(len(valid_series))
    missing_count = total_rows - valid_count

    if valid_count == 0:
        return {
            "column": column,
            "question_type": "single_choice",
            "total_rows": total_rows,
            "valid_count": 0,
            "missing_count": missing_count,
            "summary_df": pd.DataFrame(columns=["option", "count", "percentage", "valid_denominator"]),
            "top_option": None,
            "least_option": None,
            "denominator_note": "No valid responses for this question.",
        }

    counts = valid_series.value_counts()
    summary_df = pd.DataFrame(
        {
            "option": counts.index.tolist(),
            "count": counts.values.astype(int),
            "percentage": np.round(100.0 * counts.values / valid_count, 2),
            "valid_denominator": valid_count,
        }
    )

    top_row = summary_df.iloc[0].to_dict()
    least_row = summary_df.iloc[-1].to_dict()

    return {
        "column": column,
        "question_type": "single_choice",
        "total_rows": total_rows,
        "valid_count": valid_count,
        "missing_count": missing_count,
        "summary_df": summary_df,
        "top_option": top_row,
        "least_option": least_row,
        "denominator_note": f"Percentages use n = {valid_count} valid respondents who answered this question ({missing_count} missing excluded).",
    }


def analyze_multiple_select(df: pd.DataFrame, column: str, delimiter: str = "|") -> Dict[str, Any]:
    """Analyze a multiple-select question distinguishing respondents from total selections."""
    if df is None or df.empty or column not in df.columns:
        return {
            "column": column,
            "question_type": "multiple_select",
            "total_rows": 0,
            "valid_respondents": 0,
            "missing_count": 0,
            "total_selections": 0,
            "avg_selections_per_respondent": 0.0,
            "summary_df": pd.DataFrame(
                columns=["option", "selections", "pct_of_respondents", "pct_of_selections", "valid_respondents"]
            ),
            "top_option": None,
            "denominator_note": "No valid responses available.",
        }

    total_rows = int(len(df))
    raw_valid = df[column].dropna().astype(str).str.strip()
    raw_valid = raw_valid[raw_valid != ""]

    per_respondent_lists: List[List[str]] = []
    for entry in raw_valid:
        sep = delimiter if delimiter in entry else (";" if ";" in entry else ",")
        # Deduplicate options within a single respondent so one person can't double-count an option
        items = []
        seen = set()
        for part in entry.split(sep):
            clean = part.strip()
            if clean and clean not in seen:
                items.append(clean)
                seen.add(clean)
        if items:
            per_respondent_lists.append(items)

    valid_respondents = len(per_respondent_lists)
    missing_count = total_rows - valid_respondents
    all_selections = [opt for lst in per_respondent_lists for opt in lst]
    total_selections = len(all_selections)

    if valid_respondents == 0 or total_selections == 0:
        return {
            "column": column,
            "question_type": "multiple_select",
            "total_rows": total_rows,
            "valid_respondents": 0,
            "missing_count": missing_count,
            "total_selections": 0,
            "avg_selections_per_respondent": 0.0,
            "summary_df": pd.DataFrame(
                columns=["option", "selections", "pct_of_respondents", "pct_of_selections", "valid_respondents"]
            ),
            "top_option": None,
            "denominator_note": "No valid selections available.",
        }

    counts = pd.Series(all_selections).value_counts()
    summary_df = pd.DataFrame(
        {
            "option": counts.index.tolist(),
            "selections": counts.values.astype(int),
            "pct_of_respondents": np.round(100.0 * counts.values / valid_respondents, 2),
            "pct_of_selections": np.round(100.0 * counts.values / total_selections, 2),
            "valid_respondents": valid_respondents,
        }
    )

    sum_pct_resp = round(float(summary_df["pct_of_respondents"].sum()), 2)
    return {
        "column": column,
        "question_type": "multiple_select",
        "total_rows": total_rows,
        "valid_respondents": valid_respondents,
        "missing_count": missing_count,
        "total_selections": total_selections,
        "avg_selections_per_respondent": round(total_selections / valid_respondents, 2),
        "pct_of_respondents_sum": sum_pct_resp,
        "summary_df": summary_df,
        "top_option": summary_df.iloc[0].to_dict(),
        "denominator_note": (
            f"'% of Respondents' uses n = {valid_respondents} valid respondents as denominator "
            f"(sums to {sum_pct_resp}% because respondents may choose multiple options). "
            f"Total option selections = {total_selections}."
        ),
    }


def analyze_yes_no(df: pd.DataFrame, column: str = "overall_satisfied") -> Dict[str, Any]:
    """Analyze a binary Yes/No question using valid Yes + No answers as denominator."""
    empty_res = {
        "column": column,
        "question_type": "yes_no",
        "total_rows": int(len(df)) if df is not None else 0,
        "valid_count": 0,
        "missing_count": int(len(df)) if df is not None else 0,
        "yes_count": 0,
        "no_count": 0,
        "yes_pct": 0.0,
        "no_pct": 0.0,
        "summary_df": pd.DataFrame(columns=["option", "count", "percentage"]),
        "denominator_note": "No valid Yes/No responses available.",
    }
    if df is None or df.empty or column not in df.columns:
        return empty_res

    s = df[column].dropna().astype(str).str.strip().str.title()
    valid = s[s.isin(["Yes", "No"])]
    valid_count = int(len(valid))
    missing_count = int(len(df)) - valid_count
    if valid_count == 0:
        return empty_res

    yes_count = int((valid == "Yes").sum())
    no_count = int((valid == "No").sum())
    yes_pct = round(100.0 * yes_count / valid_count, 2)
    no_pct = round(100.0 * no_count / valid_count, 2)

    summary_df = pd.DataFrame(
        {
            "option": ["Yes", "No"],
            "count": [yes_count, no_count],
            "percentage": [yes_pct, no_pct],
        }
    )
    return {
        "column": column,
        "question_type": "yes_no",
        "total_rows": int(len(df)),
        "valid_count": valid_count,
        "missing_count": missing_count,
        "yes_count": yes_count,
        "no_count": no_count,
        "yes_pct": yes_pct,
        "no_pct": no_pct,
        "summary_df": summary_df,
        "denominator_note": f"Percentages use n = {valid_count} valid Yes/No responses ({missing_count} missing/invalid excluded).",
    }


def analyze_rating(
    df: pd.DataFrame,
    column: str = "satisfaction_rating",
    scale_min: int = 1,
    scale_max: int = 5,
    is_likert: bool = True,
) -> Dict[str, Any]:
    """Analyze Likert (1-5) or numerical rating questions (e.g., 0-10)."""
    empty_res = {
        "column": column,
        "question_type": "likert" if is_likert else "numeric_rating",
        "total_rows": int(len(df)) if df is not None else 0,
        "valid_count": 0,
        "missing_count": int(len(df)) if df is not None else 0,
        "mean": None,
        "median": None,
        "std": None,
        "min": None,
        "max": None,
        "top_two_box_pct": None,
        "bottom_two_box_pct": None,
        "distribution_df": pd.DataFrame(columns=["rating", "label", "count", "percentage"]),
        "denominator_note": "No valid numerical ratings available.",
    }
    if df is None or df.empty or column not in df.columns:
        return empty_res

    num = pd.to_numeric(df[column], errors="coerce")
    valid = num[(num >= scale_min) & (num <= scale_max)].dropna()
    valid_count = int(len(valid))
    missing_count = int(len(df)) - valid_count
    if valid_count == 0:
        return empty_res

    counts = valid.round().astype(int).value_counts()
    rows = []
    for r in range(scale_min, scale_max + 1):
        c = int(counts.get(r, 0))
        lbl = LIKERT_LABELS.get(r, str(r)) if is_likert else str(r)
        rows.append(
            {
                "rating": r,
                "label": lbl,
                "count": c,
                "percentage": round(100.0 * c / valid_count, 2),
            }
        )
    dist_df = pd.DataFrame(rows)

    top_two_pct = None
    bot_two_pct = None
    if is_likert and scale_max == 5:
        top_two_pct = round(100.0 * (valid >= 4).sum() / valid_count, 2)
        bot_two_pct = round(100.0 * (valid <= 2).sum() / valid_count, 2)

    return {
        "column": column,
        "question_type": "likert" if is_likert else "numeric_rating",
        "total_rows": int(len(df)),
        "valid_count": valid_count,
        "missing_count": missing_count,
        "mean": round(float(valid.mean()), 2),
        "median": round(float(valid.median()), 2),
        "std": round(float(valid.std(ddof=1)), 2) if valid_count > 1 else 0.0,
        "min": int(valid.min()),
        "max": int(valid.max()),
        "top_two_box_pct": top_two_pct,
        "bottom_two_box_pct": bot_two_pct,
        "distribution_df": dist_df,
        "denominator_note": f"Statistics use n = {valid_count} valid ratings in [{scale_min}, {scale_max}] ({missing_count} missing/invalid excluded).",
    }


def analyze_group_comparison(
    df: pd.DataFrame,
    group_col: str,
    target_col: str,
    min_group_size: int = MIN_GROUP_SIZE,
) -> Dict[str, Any]:
    """Cross-tabulate a categorical target against a regional/demographic group with privacy suppression."""
    if df is None or df.empty or group_col not in df.columns or target_col not in df.columns:
        return {
            "group_col": group_col,
            "target_col": target_col,
            "crosstab_counts": pd.DataFrame(),
            "crosstab_pct": pd.DataFrame(),
            "suppressed_groups": [],
            "valid_count": 0,
            "privacy_note": "Required columns unavailable.",
        }

    subset = df[[group_col, target_col]].dropna().copy()
    subset[group_col] = subset[group_col].astype(str).str.strip()
    subset[target_col] = subset[target_col].astype(str).str.strip()
    subset = subset[(subset[group_col] != "") & (subset[target_col] != "")]

    if subset.empty:
        return {
            "group_col": group_col,
            "target_col": target_col,
            "crosstab_counts": pd.DataFrame(),
            "crosstab_pct": pd.DataFrame(),
            "suppressed_groups": [],
            "valid_count": 0,
            "privacy_note": "No valid paired responses.",
        }

    group_sizes = subset[group_col].value_counts()
    suppressed = sorted(group_sizes[group_sizes < min_group_size].index.tolist())
    keep_groups = group_sizes[group_sizes >= min_group_size].index.tolist()

    filtered = subset[subset[group_col].isin(keep_groups)]
    if filtered.empty:
        return {
            "group_col": group_col,
            "target_col": target_col,
            "crosstab_counts": pd.DataFrame(),
            "crosstab_pct": pd.DataFrame(),
            "suppressed_groups": suppressed,
            "valid_count": 0,
            "privacy_note": f"All groups suppressed (n < {min_group_size}) to protect respondent privacy.",
        }

    ct_counts = pd.crosstab(filtered[group_col], filtered[target_col])
    ct_pct = ct_counts.div(ct_counts.sum(axis=1), axis=0).mul(100).round(2)

    privacy_note = (
        f"Groups with fewer than {min_group_size} respondents suppressed: {', '.join(suppressed)}."
        if suppressed
        else f"All displayed groups meet minimum privacy threshold (n >= {min_group_size})."
    )
    return {
        "group_col": group_col,
        "target_col": target_col,
        "crosstab_counts": ct_counts,
        "crosstab_pct": ct_pct,
        "suppressed_groups": suppressed,
        "valid_count": int(len(filtered)),
        "privacy_note": privacy_note,
    }


def analyze_rating_by_group(
    df: pd.DataFrame,
    group_col: str,
    rating_col: str = "satisfaction_rating",
    min_group_size: int = MIN_GROUP_SIZE,
) -> Tuple[pd.DataFrame, List[str]]:
    """Aggregate numerical/Likert rating stats by group with minimum-group-size safeguard."""
    if df is None or df.empty or group_col not in df.columns or rating_col not in df.columns:
        return pd.DataFrame(), []

    sub = df[[group_col, rating_col]].copy()
    sub[rating_col] = pd.to_numeric(sub[rating_col], errors="coerce")
    sub = sub.dropna(subset=[group_col, rating_col])
    sub[group_col] = sub[group_col].astype(str).str.strip()
    sub = sub[sub[group_col] != ""]

    if sub.empty:
        return pd.DataFrame(), []

    grouped = sub.groupby(group_col)[rating_col].agg(
        responses="count",
        mean_rating="mean",
        median_rating="median",
        std_rating="std",
        min_rating="min",
        max_rating="max",
    ).reset_index()

    suppressed = grouped.loc[grouped["responses"] < min_group_size, group_col].tolist()
    kept = grouped.loc[grouped["responses"] >= min_group_size].copy()
    if not kept.empty:
        kept["mean_rating"] = kept["mean_rating"].round(2)
        kept["median_rating"] = kept["median_rating"].round(2)
        kept["std_rating"] = kept["std_rating"].fillna(0).round(2)
        kept = kept.sort_values(by="mean_rating", ascending=False).reset_index(drop=True)

    return kept, suppressed


def analyze_trends(df: pd.DataFrame, freq: str = "D", timestamp_col: str = "timestamp") -> pd.DataFrame:
    """Aggregate response submissions over time ('D' daily, 'W' weekly, 'ME' monthly)."""
    if df is None or df.empty or timestamp_col not in df.columns:
        return pd.DataFrame(columns=["period", "responses", "cumulative_responses", "avg_satisfaction"])

    sub = df.copy()
    sub[timestamp_col] = pd.to_datetime(sub[timestamp_col], errors="coerce")
    sub = sub.dropna(subset=[timestamp_col])
    if sub.empty:
        return pd.DataFrame(columns=["period", "responses", "cumulative_responses", "avg_satisfaction"])

    sub = sub.set_index(timestamp_col).sort_index()
    # Map legacy 'M' alias safely to 'ME' for pandas 2.2+
    pd_freq = "ME" if freq == "M" else freq

    counts = sub.resample(pd_freq).size().rename("responses")
    out = counts.to_frame()
    out["cumulative_responses"] = out["responses"].cumsum()

    if "satisfaction_rating" in sub.columns:
        sat_num = pd.to_numeric(sub["satisfaction_rating"], errors="coerce")
        out["avg_satisfaction"] = sat_num.resample(pd_freq).mean().round(2)
    else:
        out["avg_satisfaction"] = np.nan

    out = out.reset_index().rename(columns={timestamp_col: "period"})
    if pd_freq == "D":
        out["period_label"] = out["period"].dt.strftime("%Y-%m-%d")
    elif pd_freq == "W":
        out["period_label"] = out["period"].dt.strftime("%Y-%m-%d")
    else:
        out["period_label"] = out["period"].dt.strftime("%Y-%m")

    return out


def build_question_response_summary(df: pd.DataFrame, catalog_df: pd.DataFrame) -> pd.DataFrame:
    """Build response completeness & summary table across every question in catalog."""
    if catalog_df is None or catalog_df.empty:
        return pd.DataFrame()
    total_rows = int(len(df)) if df is not None else 0
    rows = []
    for _, q in catalog_df.iterrows():
        col = q["question_column"]
        if df is not None and col in df.columns:
            valid = int(df[col].dropna().astype(str).str.strip().ne("").sum())
        else:
            valid = 0
        missing = max(total_rows - valid, 0)
        rate = round(100.0 * valid / total_rows, 2) if total_rows > 0 else 0.0
        rows.append(
            {
                "question_id": q["question_id"],
                "question_type": q["question_type"],
                "question_column": col,
                "question_text": q["question_text"],
                "valid_responses": valid,
                "missing_responses": missing,
                "completion_rate_pct": rate,
            }
        )
    return pd.DataFrame(rows)
