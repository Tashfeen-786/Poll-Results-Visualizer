# GitHub Repository, Resume & Social Portfolio Guide

**Developed by Mohammad Tashfeen**

## Repository Details
- **Suggested Repository Name:** `Poll-Results-Visualizer`
- **Short Description:** End-to-end Python & Streamlit survey analytics platform supporting 6 question types, CSV/Excel/Google Forms imports, automated data cleaning, statistical tests, word clouds, rule-based insights, and exportable reports.
- **Suggested GitHub Topics:** `data-science`, `survey-analytics`, `streamlit`, `plotly`, `python`, `pandas`, `data-visualization`, `wordcloud`, `exploratory-data-analysis`, `pytest`, `portfolio-project`

## Recommended Commit History & Git Commands
```powershell
git init
git add .gitignore LICENSE README.md requirements.txt run_project.bat
git commit -m "chore: initialize Poll Results Visualizer repository structure and license"

git add src/data_generation src/importers src/validation src/preprocessing
git commit -m "feat: add synthetic generator, multi-format importer, validation, and cleaning pipeline"

git add src/analysis src/statistics src/text_analysis src/insights src/reports src/visualization
git commit -m "feat: implement multi-question analytics, stats tests, text analysis, charts, and exports"

git add app/ scripts/ notebooks/ tests/
git commit -m "feat: build 12-view Streamlit dashboard, pipeline scripts, notebook, and 24 pytest tests"

git add data/ outputs/ images/ docs/ presentations/
git commit -m "docs: add verified outputs, 15 screenshots, 21-slide PPTX, and technical documentation"

git branch -M main
git remote add origin https://github.com/<your-username>/Poll-Results-Visualizer.git
git push -u origin main
```
*(Do not push to a remote account without your explicit review and authorization.)*

## Resume Project Description (3 Bullet Points)
- **Poll Results Visualizer** | *Python, Pandas, NumPy, Plotly, Matplotlib, Seaborn, WordCloud, SciPy, Streamlit, Pytest*
- Engineered a modular survey analytics platform supporting **6 question types** (single-choice, multiple-select, Yes/No, Likert 1–5, numeric 0–10, open-text) with flexible CSV, Excel, and Google Forms import, cleaning 618 raw responses into 600 unique records (18 duplicates removed, 94 cells standardized, 14 invalid ratings flagged).
- Built a **12-view interactive Streamlit dashboard** featuring denominator-aware aggregations, 95% Wilson CIs, Chi-square & Kruskal-Wallis tests, offline word cloud/lexicon feedback analysis, privacy small-group suppression (`n < 5`), and multi-format report exports (`.xlsx`, `.md`, `.html`, `.csv`).
- Validated end-to-end reliability with **24 automated Pytest tests (100% passing)**, **14 static visualizations**, **15 Playwright-captured app screenshots**, and a **21-slide stakeholder presentation**.

## LinkedIn Project Showcase Post
🚀 Just completed **Poll Results Visualizer** — an end-to-end Data Science & Survey Analytics platform built with Python and Streamlit!

Instead of building a basic single-chart script, I designed it to solve real survey-data challenges:
✅ Multi-format imports: CSV, Excel (.xlsx), and Google Forms exports with alias-based column mapping
✅ 6 supported question types: Single-Choice, Multiple-Select (explicit respondent denominator), Yes/No, Likert (1–5), Numeric (0–10), and Open-Text
✅ Honest data cleaning: removes duplicates, preserves `"Power BI"` casing, never turns `NaN` feedback into `"nan"`, and flags out-of-range ratings without silent coercion
✅ Statistical rigor: 95% Wilson CIs, Chi-square association tests, and non-parametric Kruskal-Wallis comparisons
✅ Offline open-text analysis: WordCloud, bigrams, comment lengths & clearly labeled heuristic lexicon sentiment
✅ Privacy-safe design: anonymous IDs only + automatic small-group suppression (`n < 5`)
✅ Verified deliverables: 12-view Streamlit app, 14 charts, 15 genuine screenshots, 24/24 Pytest tests passing, Excel/HTML/MD/CSV exports, and a 21-slide deck.

*(Note: Demonstration runs on clearly labeled synthetic data — no real PII collected.)*

#DataScience #Python #Streamlit #DataAnalytics #DataVisualization #Plotly #SurveyAnalytics #PortfolioProject

## Instagram Project Caption
Turning messy survey rows into clear visual stories! 📊✨
Built **Poll Results Visualizer** using Python, Pandas, Plotly, WordCloud & Streamlit — featuring 12 interactive dashboard views, automated cleaning, statistical testing, and 24/24 passing tests. Developed by Mohammad Tashfeen. 🚀
#DataScience #Python #Streamlit #Analytics #DataVisualization #TechPortfolio
