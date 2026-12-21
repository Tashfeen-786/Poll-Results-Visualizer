# Presentation Script, Viva Guide & Project Explanations

**Developed by Mohammad Tashfeen**

## 3-Minute Live Demonstration Script
1. **Intro (0:00–0:25):** Open `Overview Dashboard`. Highlight the synthetic demo survey (`600` respondents, `6` question types, `3,460` valid responses) and show that sidebar filters dynamically update every chart.
2. **Import & Cleaning (0:25–0:55):** Open `Data Import` (point out CSV, Excel, Google Forms auto-detection) → `Dataset Explorer` → `Data Quality Audit Report` tab showing `18` duplicates removed, `94` cells standardized, `14` invalid ratings flagged without silent coercion.
3. **Question-Specific Analytics (0:55–1:40):** Walk through `Multiple-Choice Analysis` (switch between Q1 Single-Choice and Q2 Multiple-Select to explain why `% of Respondents` sums > 100%), `Yes/No Analysis`, and `Satisfaction Analysis` (mean `3.87`, median `4.0`, Kruskal-Wallis).
4. **Segments & Trends (1:40–2:10):** Open `Regional & Demographic` (switch Region ↔ Study Track, mention privacy suppression `n < 5` and Chi-square Cramér's V = `0.3065`), then `Response Trends` (toggle Daily/Weekly/Monthly & Cumulative).
5. **Text & Insights (2:10–2:45):** Open `Text Feedback Analysis` (WordCloud, bigrams, heuristic sentiment caveat, comment table), then `Insights & Reports` (show structured Finding/Interpretation/Explanation/Recommendation cards and Excel/HTML/MD/CSV downloads).
6. **Optional Demo & Close (2:45–3:00):** Mention `Local Live Poll (Demo)` (clearly labeled local simulated form) and `Project Information` (architecture, limitations, author credit).

## Manual Workflow Explanation
1. Export or generate survey CSV/Excel data.
2. Inspect headers, missing values, duplicates, and out-of-range ratings.
3. Run cleaning rules to standardize categories and preserve partial valid responses.
4. Aggregate each question type using its exact valid denominator.
5. Generate visual summaries, statistical checks, and keyword visuals.
6. Document findings alongside limitations before sharing reports.

## Viva Preparation Tips
- Know *why* `dropna()` blindly on all columns hurts survey counts.
- Know *why* multiple-select percentages exceed `100%`.
- Know *why* Kruskal-Wallis fits ordinal Likert data well.
- Emphasize privacy safeguards (no PII, `n < 5` suppression) and synthetic-data disclaimers.
- Always state honestly: correlation ≠ causation, and lexicon sentiment is a heuristic estimate.
