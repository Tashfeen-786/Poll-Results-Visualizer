# Interview Preparation Guide — Poll Results Visualizer

**Developed by Mohammad Tashfeen**

## 10 Core Technical & Analytical Questions

1. **Explain your Poll Results Visualizer project.**  
   I built an end-to-end Python and Streamlit survey analytics application that ingests raw CSV, Excel, Google Forms exports, or synthetic poll data, validates and cleans inconsistencies, analyzes six question types with exact denominators, runs statistical tests and offline text analysis, visualizes results interactively, and exports Excel, Markdown, HTML, and CSV reports.

2. **What problem does this project solve?**  
   Raw survey exports are messy and slow to interpret manually. This tool automates validation, cleaning, aggregation, visualization, and structured insight generation — turning rows of responses into clear, decision-ready summaries while preventing silent calculation bugs.

3. **What data did you use?**  
   A reproducible synthetic survey (`seed=42`, `600` unique respondents + `18` controlled duplicate rows in raw data) titled *Student Technology and Learning Tool Preference Survey*, plus bundled Google Forms CSV and Excel samples. Zero personal names, emails, or phone numbers are collected.

4. **What tools and libraries did you use?**  
   Python, Pandas, NumPy, Matplotlib, Seaborn, Plotly, WordCloud, Streamlit, OpenPyXL, SciPy, Scikit-learn, Pillow, Python-pptx, Playwright (for automated screenshots), and Pytest (24 passing unit/integration tests).

5. **How did you process and clean the poll data?**  
   I removed 18 exact/ID duplicates, standardized 94 cells using canonical lookup maps (so `"power-bi"` becomes `"Power BI"`, not `"Power Bi"`), flagged 14 invalid/out-of-range ratings as `NaN` rather than coercing them, parsed timestamps safely, and cleaned open-text feedback without converting `NaN` into `"nan"`. Partial respondents were preserved so blank optional feedback never deletes valid closed-ended votes.

6. **How do percentage calculations differ between single-choice and multiple-select?**  
   For single-choice (`Q1`), percentages divide option votes by valid respondents answering `Q1` (`n=594`), summing to 100%. For multiple-select (`Q2`), respondents can choose several options (`1,614` selections across `600` respondents), so `% of Respondents` sums to `269%` — I always report both respondent count and total selections explicitly.

7. **What statistical tests did you add and why?**  
   Wilson 95% confidence intervals for binomial proportions, Chi-square test of independence with Cramér's V effect size for categorical associations (`study_track` vs `preferred_tool`: χ²=`223.17`, p<`0.0001`, V=`0.3065`), and the non-parametric Kruskal-Wallis H-test for ordinal Likert ratings across groups (region: H=`11.56`, p=`0.0209`), all with explicit assumption and non-causation warnings.

8. **How did you handle open-text feedback and sentiment?**  
   Excluded blank/null comments, normalized case/punctuation, filtered stopwords offline, computed unigrams/bigrams and word clouds, and added a transparent lexicon-based sentiment heuristic with a 2-word negation window — explicitly labeled as heuristic/model-derived rather than verified human sentiment.

9. **What challenges did you face and how did you solve them?**  
   Fixing subtle bugs common in beginner survey code (like `"Power Bi"` title-casing, `NaN` turning into `"nan"` in word clouds, and unfiltered line charts in Streamlit), designing flexible column mapping for messy Google Forms exports, and suppressing small demographic cells (`n < 5`) for privacy.

10. **How would you explain this project to a non-technical person?**  
    I built an interactive web tool that takes messy survey spreadsheets, cleans up duplicates and typos, calculates fair vote percentages, and displays easy-to-read charts, word clouds, and written takeaways so anyone can quickly understand what respondents prefer.

## HR Explanation (30 Seconds)
"In my Poll Results Visualizer project, I built a complete, tested analytics dashboard that converts raw survey files into accurate insights. It demonstrates data cleaning, statistics, interactive visualization, privacy awareness, and full-stack Python delivery — running locally with 24 automated tests and exportable reports."

## Technical Explanation (60 Seconds)
"It's a modular ETL-to-analytics application separating `src/` (generation, import, validation, cleaning, multi-question analysis, SciPy stats, offline NLP, dual Plotly/Matplotlib visualization, rule-based insights, OOXML/HTML/MD export) from `app/` (12-view custom-themed Streamlit app). Every visual strictly tracks filtered state, denominators exclude missing data explicitly, multiple-select distinguishes respondents from selections, and Pytest verifies 24 core and edge-case behaviors."
