"""Statistically justified survey tests and confidence intervals.

Includes explicit assumption checks and non-probability sample cautions.
Never conflates statistical significance with practical importance or causation.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List

import numpy as np
import pandas as pd
from scipy import stats


def wilson_confidence_interval(successes: int, total: int, z: float = 1.959964) -> Dict[str, Any]:
    """Compute Wilson score confidence interval for a binomial proportion."""
    if total <= 0 or successes < 0 or successes > total:
        return {"proportion_pct": 0.0, "lower_pct": 0.0, "upper_pct": 0.0, "margin_pct": 0.0, "n": total}

    p = successes / total
    denom = 1.0 + (z**2) / total
    center = (p + (z**2) / (2.0 * total)) / denom
    half_width = (z * math.sqrt((p * (1.0 - p) + (z**2) / (4.0 * total)) / total)) / denom

    lower = max(0.0, center - half_width)
    upper = min(1.0, center + half_width)
    return {
        "proportion_pct": round(100.0 * p, 2),
        "lower_pct": round(100.0 * lower, 2),
        "upper_pct": round(100.0 * upper, 2),
        "margin_pct": round(100.0 * half_width, 2),
        "n": int(total),
    }


def proportion_ci_table(summary_df: pd.DataFrame, count_col: str = "count", option_col: str = "option") -> pd.DataFrame:
    """Attach 95% Wilson confidence intervals to a single-choice or Yes/No summary table."""
    if summary_df is None or summary_df.empty:
        return pd.DataFrame()
    total = int(summary_df[count_col].sum())
    if total <= 0:
        return pd.DataFrame()

    rows = []
    for _, row in summary_df.iterrows():
        c = int(row[count_col])
        ci = wilson_confidence_interval(c, total)
        rows.append(
            {
                "option": row[option_col],
                "count": c,
                "percentage": ci["proportion_pct"],
                "ci_95_lower": ci["lower_pct"],
                "ci_95_upper": ci["upper_pct"],
                "half_width_pct": ci["margin_pct"],
            }
        )
    return pd.DataFrame(rows)


def chi_square_association_test(
    df: pd.DataFrame,
    col_a: str,
    col_b: str,
    alpha: float = 0.05,
) -> Dict[str, Any]:
    """Run Chi-square test of independence between two categorical variables.

    Includes expected-frequency assumption check and Cramér's V effect size.
    """
    base = {
        "test_name": "Chi-Square Test of Independence",
        "variables": f"{col_a} vs {col_b}",
        "valid": False,
        "alpha": alpha,
        "assumption_note": (
            "Assumes independent observations and sufficiently large expected cell counts "
            "(generally >= 5 in at least 80% of cells)."
        ),
        "limitation_note": (
            "Statistically significant association does NOT imply causation. For convenience "
            "or synthetic samples, results describe this dataset only and cannot be generalized "
            "to an entire population."
        ),
    }
    if df is None or df.empty or col_a not in df.columns or col_b not in df.columns:
        base["interpretation"] = "Required columns are missing or dataset is empty."
        return base

    sub = df[[col_a, col_b]].dropna().copy()
    sub[col_a] = sub[col_a].astype(str).str.strip()
    sub[col_b] = sub[col_b].astype(str).str.strip()
    sub = sub[(sub[col_a] != "") & (sub[col_b] != "")]

    if sub.empty:
        base["interpretation"] = "No valid paired observations available."
        return base

    ct = pd.crosstab(sub[col_a], sub[col_b])
    if ct.shape[0] < 2 or ct.shape[1] < 2:
        base["interpretation"] = "At least two categories are required in each variable to run Chi-square."
        return base

    chi2, p_val, dof, expected = stats.chi2_contingency(ct)
    n = int(ct.values.sum())
    min_dim = min(ct.shape[0] - 1, ct.shape[1] - 1)
    cramers_v = float(math.sqrt(chi2 / (n * min_dim))) if n > 0 and min_dim > 0 else 0.0

    pct_expected_ge_5 = round(100.0 * float((expected >= 5).sum()) / expected.size, 1)
    assumption_met = pct_expected_ge_5 >= 80.0 and float(expected.min()) >= 1.0

    if cramers_v < 0.1:
        effect_label = "negligible"
    elif cramers_v < 0.3:
        effect_label = "small-to-moderate"
    elif cramers_v < 0.5:
        effect_label = "moderate-to-large"
    else:
        effect_label = "large"

    significant = bool(p_val < alpha)
    if significant:
        interp = (
            f"Evidence of an association between '{col_a}' and '{col_b}' in this dataset "
            f"(χ² = {chi2:.2f}, df = {dof}, p = {p_val:.4g}, Cramér's V = {cramers_v:.3f} [{effect_label} effect])."
        )
    else:
        interp = (
            f"No statistically significant association detected between '{col_a}' and '{col_b}' "
            f"at α = {alpha} (χ² = {chi2:.2f}, df = {dof}, p = {p_val:.4g}, Cramér's V = {cramers_v:.3f})."
        )
    if not assumption_met:
        interp += (
            f" Caution: only {pct_expected_ge_5}% of expected cells are >= 5 "
            f"(min expected = {expected.min():.2f}); treat the p-value cautiously."
        )

    base.update(
        {
            "valid": True,
            "n": n,
            "chi2_statistic": round(float(chi2), 4),
            "p_value": round(float(p_val), 6),
            "degrees_of_freedom": int(dof),
            "cramers_v": round(cramers_v, 4),
            "effect_size_label": effect_label,
            "pct_expected_ge_5": pct_expected_ge_5,
            "min_expected_count": round(float(expected.min()), 2),
            "assumption_met": assumption_met,
            "statistically_significant": significant,
            "interpretation": interp,
        }
    )
    return base


def kruskal_wallis_rating_test(
    df: pd.DataFrame,
    group_col: str,
    rating_col: str = "satisfaction_rating",
    alpha: float = 0.05,
    min_group_size: int = 5,
) -> Dict[str, Any]:
    """Non-parametric Kruskal-Wallis H-test comparing ordinal ratings across groups."""
    base = {
        "test_name": "Kruskal-Wallis H-Test (Non-Parametric)",
        "variables": f"{rating_col} across {group_col}",
        "valid": False,
        "alpha": alpha,
        "assumption_note": (
            "Suitable for ordinal Likert scales without requiring normality. Assumes independent "
            "observations and compares rank distributions across groups (n >= 5 per group)."
        ),
        "limitation_note": (
            "Does not prove causation and does not pinpoint which specific pair of groups differs "
            "without post-hoc testing. Non-probability/synthetic sample caution applies."
        ),
    }
    if df is None or df.empty or group_col not in df.columns or rating_col not in df.columns:
        base["interpretation"] = "Required columns are missing or dataset is empty."
        return base

    sub = df[[group_col, rating_col]].copy()
    sub[rating_col] = pd.to_numeric(sub[rating_col], errors="coerce")
    sub = sub.dropna(subset=[group_col, rating_col])
    sub[group_col] = sub[group_col].astype(str).str.strip()
    sub = sub[sub[group_col] != ""]

    groups: List[np.ndarray] = []
    group_names: List[str] = []
    for gname, gdf in sub.groupby(group_col):
        if len(gdf) >= min_group_size:
            groups.append(gdf[rating_col].to_numpy(dtype=float))
            group_names.append(str(gname))

    if len(groups) < 2:
        base["interpretation"] = f"Need at least 2 groups with n >= {min_group_size} valid ratings."
        return base

    h_stat, p_val = stats.kruskal(*groups)
    significant = bool(p_val < alpha)
    if significant:
        interp = (
            f"Rating distributions differ significantly across '{group_col}' groups "
            f"(H = {h_stat:.2f}, p = {p_val:.4g}, groups tested = {len(groups)}). "
            "Inspect group medians and boxplots to judge practical importance."
        )
    else:
        interp = (
            f"No statistically significant difference in '{rating_col}' across '{group_col}' groups "
            f"(H = {h_stat:.2f}, p = {p_val:.4g}, groups tested = {len(groups)})."
        )

    base.update(
        {
            "valid": True,
            "groups_tested": group_names,
            "total_n": int(sum(len(g) for g in groups)),
            "h_statistic": round(float(h_stat), 4),
            "p_value": round(float(p_val), 6),
            "statistically_significant": significant,
            "interpretation": interp,
        }
    )
    return base
