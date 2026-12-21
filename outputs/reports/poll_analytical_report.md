# Poll Results Visualizer — Analytical Summary Report

- **Survey:** Student Technology and Learning Tool Preference Survey (Synthetic Demo)
- **Generated:** 2026-12-21 19:45
- **Developed by:** Mohammad Tashfeen
- **Data Notice:** Demonstration uses clearly labeled synthetic survey responses (zero real PII).

## 1. Key Metrics Overview

| Metric | Value |
| --- | --- |
| Total Respondents (filtered) | 600 |
| Total Valid Question Responses | 3460 |
| Number of Questions | 6 |
| Most Popular Tool (Q1) | Python (39.9%) |
| Overall Satisfied 'Yes' Share (Q3) | 79.22% |
| Average Satisfaction Rating (Q4, 1–5) | 3.87 (Median: 4.0) |
| Average Recommendation (Q5, 0–10) | 6.86 |
| Non-Empty Open-Text Comments (Q6) | 509 |
| Submission Date Range | 2026-09-15 to 2026-12-14 |

## 2. Data Cleaning Summary

- Raw rows loaded: **618**
- Duplicate rows removed: **18**
- Cells standardized (whitespace/casing/aliases): **94**
- Invalid/out-of-range ratings flagged & set to missing: **14**
- Invalid timestamps flagged: **3**
- Final cleaned respondent records: **600**

## 3. Single-Choice Results (Q1: Preferred Tool)

Percentages use n = 594 valid respondents who answered this question (6 missing excluded).

| Option | Votes | Share (%) | 95% Wilson CI |
| --- | ---: | ---: | --- |
| Python | 237 | 39.90% | [36.0%, 43.9%] |
| Excel | 143 | 24.07% | [20.8%, 27.7%] |
| Power BI | 103 | 17.34% | [14.5%, 20.6%] |
| Tableau | 66 | 11.11% | [8.8%, 13.9%] |
| R | 45 | 7.58% | [5.7%, 10.0%] |

## 4. Multiple-Select Results (Q2: Learning Resources)

'% of Respondents' uses n = 600 valid respondents as denominator (sums to 269.0% because respondents may choose multiple options). Total option selections = 1614.

| Resource | Selections | % of Respondents | % of All Selections |
| --- | ---: | ---: | ---: |
| YouTube Tutorials | 389 | 64.83% | 24.10% |
| Online Courses | 319 | 53.17% | 19.76% |
| Practice Projects | 291 | 48.50% | 18.03% |
| Official Documentation | 239 | 39.83% | 14.81% |
| Interactive Notebooks | 213 | 35.50% | 13.20% |
| Study Groups | 163 | 27.17% | 10.10% |

## 5. Statistical Association & Group Tests

- **Chi-Square Test of Independence (study_track vs preferred_tool):** Evidence of an association between 'study_track' and 'preferred_tool' in this dataset (χ² = 223.17, df = 16, p = 1.576e-38, Cramér's V = 0.306 [moderate-to-large effect]).
- **Kruskal-Wallis H-Test (Non-Parametric) (satisfaction_rating across region):** Rating distributions differ significantly across 'region' groups (H = 11.56, p = 0.02091, groups tested = 5). Inspect group medians and boxplots to judge practical importance.
- *Caution:* Statistically significant association does NOT imply causation. For convenience or synthetic samples, results describe this dataset only and cannot be generalized to an entire population.

## 6. Generated Insights

### 1. Most Selected Option: Python
- **Value:** Python — 237 votes (39.9%) (n = 594)
- **Finding:** 'Python' received the highest share with 237 of 594 valid responses (39.9%).
- **Interpretation:** Within this filtered respondent group, 'Python' leads preference ahead of other listed tools.
- **Possible Explanation:** Stronger adoption among larger study tracks (e.g., Data Science / CS) and broad tutorial availability may contribute to higher selection.
- **Recommendation:** Prioritize 'Python' learning materials while reviewing whether smaller-share tools still serve specialized curriculum needs.
- **Context:** *Describes this filtered sample only; not a generalizable market share estimate.*

### 2. Least Selected Option: R
- **Value:** R — 45 votes (7.58%) (n = 594)
- **Finding:** 'R' received the fewest selections with 45 of 594 valid responses (7.58%).
- **Interpretation:** Lower selection share may reflect niche usage rather than poor quality.
- **Possible Explanation:** Smaller cohort representation or steeper onboarding expectations could limit adoption.
- **Recommendation:** Inspect satisfaction ratings specifically for 'R' before deciding whether to expand or consolidate support.
- **Context:** *Share calculated on valid non-missing Q1 responses only.*

### 3. Top Learning Resource: YouTube Tutorials
- **Value:** 64.83% of respondents (389 selections) (n = 600)
- **Finding:** 'YouTube Tutorials' was chosen by 389 of 600 valid respondents (64.83%). Average selections per respondent: 2.69.
- **Interpretation:** Respondents rely on multiple complementary resources rather than a single channel.
- **Possible Explanation:** Free visual and hands-on resources often supplement formal documentation during coursework.
- **Recommendation:** Pair concise video walkthroughs with practical exercises when designing future workshops.
- **Context:** *Multiple-select percentages sum above 100% because respondents can select several options.*

### 4. Overall Satisfaction Share (Yes vs No)
- **Value:** Yes: 79.22% (469) | No: 20.78% (123) (n = 592)
- **Finding:** 469 of 592 valid respondents (79.22%) answered 'Yes', while 123 (20.78%) answered 'No'.
- **Interpretation:** Majority positive sentiment exists in this dataset, though a meaningful minority reports dissatisfaction.
- **Possible Explanation:** Dissatisfied respondents may encounter setup hurdles, licensing costs, or laptop performance constraints.
- **Recommendation:** Segment 'No' responses by tool and open-text feedback to target the highest-friction pain points.
- **Context:** *Denominator includes valid Yes/No responses only (missing excluded).*

### 5. Average Resource Satisfaction Rating
- **Value:** Mean: 3.87 / 5 | Median: 4.0 / 5 (n = 585)
- **Finding:** Across 585 valid ratings, average satisfaction is 3.87 (median = 4.0, std = 1.06). Top-two-box (4 or 5): 70.77%; bottom-two-box (1 or 2): 11.97%.
- **Interpretation:** Scores lean positive, with the bulk of respondents selecting Satisfied (4) or Very satisfied (5).
- **Possible Explanation:** Variation across tools and regions likely reflects differences in beginner support and documentation clarity.
- **Recommendation:** Monitor bottom-two-box ratings (1–2) closely to identify targeted resource improvements.
- **Context:** *Invalid or out-of-range ratings were flagged and excluded from all averages.*

### 6. Highest Response Region: North
- **Value:** North — 181 responses (30.17%) (n = 600)
- **Finding:** The 'North' region contributed 181 responses (30.17% of region-labeled records).
- **Interpretation:** Overall aggregate metrics weigh responses from larger regions more heavily.
- **Possible Explanation:** Uneven distribution may reflect survey outreach reach rather than true population size.
- **Recommendation:** Always compare regional preferences using percentages within each region, not raw vote counts alone.
- **Context:** *Groups with n < 5 are suppressed in cross-tabs to protect privacy.*

### 7. Regional Satisfaction Spread
- **Value:** South (4.02) vs Central (3.61) — Δ 0.41 (n = 585)
- **Finding:** Highest mean satisfaction is in 'South' (4.02/5, n=126) and lowest is in 'Central' (3.61/5, n=72).
- **Interpretation:** Observed mean gap of 0.41 points on a 5-point scale across qualifying regions.
- **Possible Explanation:** Tool mix, local workshop availability, or random sampling variability could contribute to the gap.
- **Recommendation:** Review regional feedback comments before assuming region itself causes satisfaction differences.
- **Context:** *Correlation does not imply causation; test with Kruskal-Wallis to assess statistical evidence.*

### 8. Leading Tool by Academic Track
- **Value:** 5 tracks compared (n = 594)
- **Finding:** Top preference per qualifying track — Business Analytics: Excel (29.32%, n=133); Commerce & Finance: Excel (56.88%, n=109); Computer Science: Python (71.43%, n=119); Data Science: Python (55.8%, n=181); Other: Excel (36.54%, n=52).
- **Interpretation:** Different academic tracks gravitate toward distinct tools aligned with their typical tasks.
- **Possible Explanation:** Curriculum exposure and career-path conventions strongly shape initial tool choice.
- **Recommendation:** Tailor onboarding tutorials by academic track rather than offering one generic track.
- **Context:** *All displayed groups meet minimum privacy threshold (n >= 5).*

### 9. Peak Weekly Activity: Week of 2026-12-06
- **Value:** 70 submissions (n = 596)
- **Finding:** Weekly submissions peaked in the week ending 2026-12-06 with 70 responses.
- **Interpretation:** Survey engagement concentrates around specific outreach windows rather than arriving uniformly.
- **Possible Explanation:** Survey launch announcements or reminder waves commonly create submission spikes.
- **Recommendation:** Schedule future survey reminders on high-engagement weekdays to sustain steady response flow.
- **Context:** *Invalid or blank timestamps were excluded from time-series aggregation.*

### 10. Most Mentioned Feedback Keywords
- **Value:** help (94), practice (91), datasets (86), better (80), charts (77) (n = 509)
- **Finding:** Across 509 non-empty comments (84.83% of filtered records; 91 blank excluded), the top filtered keywords are: help (94), practice (91), datasets (86), better (80), charts (77).
- **Interpretation:** Recurring keywords highlight themes respondents discuss most often (e.g., tutorials, datasets, documentation).
- **Possible Explanation:** Learners commonly emphasize practical guidance, setup clarity, and visualization quality.
- **Recommendation:** Read representative anonymized comments alongside keyword counts before finalizing action plans.
- **Context:** *Keyword frequency does not capture sarcasm or full sentiment nuance.*

## 7. Limitations & Privacy Safeguards

- Synthetic demonstration data does not represent any real student cohort or public electorate.
- Correlation and statistical association do not prove causation.
- No names, emails, or phone numbers are collected or exported; anonymous IDs only.
- Small aggregate groups (n < 5) are suppressed to reduce re-identification risk.

---
*Report generated by Poll Results Visualizer — Developed by Mohammad Tashfeen*