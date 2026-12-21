# Analytics & Statistical Methodology

**Developed by Mohammad Tashfeen**

## Exact Counting & Denominator Rules
1. **Single-Choice (Q1):** `percentage = (option_count / valid_respondents_answering_Q1) × 100`. Missing answers (`6` in Q1 → `n = 594`) never enter the denominator.
2. **Multiple-Select (Q2):**
   - Duplicate selections inside a single respondent row are deduplicated.
   - `pct_of_respondents = (option_selections / valid_respondents_answering_Q2) × 100`. Sum exceeds `100%` (observed `269.0%` with avg `2.69` selections/respondent across `1,614` total selections).
   - `pct_of_selections = (option_selections / total_selections) × 100` (sums to `100%`).
3. **Yes / No (Q3):** `valid Yes + No` only (`n = 592`; `8` missing excluded).
4. **Likert (Q4, 1–5) & Numeric Rating (Q5, 0–10):** Valid scores strictly within permitted scale (`n = 585` for Q4; `n = 580` for Q5). Reports mean, median, sample std dev, min, max, Top-2-Box (`4–5`), and Bottom-2-Box (`1–2`).

## Optional Statistical Methods (`src/statistics/stats_engine.py`)
- **Wilson Score 95% Confidence Intervals:** Better boundary behavior than simple Wald intervals for binomial proportions. *Assumption:* independent random sampling.
- **Chi-Square Test of Independence:** Tests association between two categorical variables (e.g., `study_track` vs `preferred_tool`), reports expected-cell-count check (`% >= 5`), and **Cramér's V** effect size. Observed: χ² = `223.17`, p < `0.0001`, Cramér's V = `0.3065` (moderate-to-large).
- **Kruskal-Wallis H-Test:** Non-parametric rank test comparing ordinal Likert ratings across 2+ groups without assuming normality. Observed across `region`: H = `11.56`, p = `0.0209`.

## Limitations & Responsible Interpretation
- Statistical significance does **not** equal practical importance and never proves causation.
- Synthetic and convenience/non-probability samples cannot be generalized to an entire population or electorate.
- Small aggregate groups (`n < 5`) are automatically suppressed to reduce re-identification risk.
