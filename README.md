# Poll Results Visualizer

> End-to-end, CPU-friendly **Survey & Poll Analytics Platform** built with Python, Pandas, NumPy, Matplotlib, Seaborn, Plotly, WordCloud, SciPy, OpenPyXL, Pytest, and Streamlit.

**Developed by Mohammad Tashfeen**

![Overview Dashboard](images/screenshots/01_overview_dashboard.png)

---

## Project Overview

**Poll Results Visualizer** converts raw poll and survey exports (CSV, Excel, Google Forms CSV, or built-in synthetic survey data) into validated, clean datasets, exact denominator-aware percentages, interactive charts, static publication-grade visualizations, keyword word clouds, transparent rule-based insights, and exportable analytical reports.

**Complete Workflow:**

```text
Poll Data Input → Data Validation → Data Cleaning → Data Processing
  → Statistical Analysis → Visualization → Insights → Decision Support
```

### Key Features
- **6 Supported Question Types:** Single-Choice (MCQ), Multiple-Select (with explicit respondent denominator!), Yes/No, Likert Rating (1–5), Numerical Rating (0–10), and Open-Text Feedback.
- **Flexible File Import:** CSV, multi-sheet Excel (`.xlsx`/`.xls`), and Google Forms CSV exports with automatic column-alias detection, interactive column mapping, and question-type overrides.
- **Production-Grade Data Cleaning:** Removes exact & ID duplicates, applies canonical option maps (preserving `"Power BI"` instead of `"Power Bi"`), validates numerical scales without silent coercion, parses timestamps safely, excludes blank feedback cleanly (never plotting `"nan"`!), and preserves partial respondents.
- **Statistical Rigor:** 95% Wilson score confidence intervals, Chi-square test of independence (with expected-count checks & Cramér's V effect size), and non-parametric Kruskal-Wallis H-test for ordinal Likert ratings.
- **Offline Open-Text Analysis:** Stopword filtering, top unigrams & bigrams, comment length analysis, WordCloud visualization, and transparent lexicon-based sentiment (explicitly labeled heuristic/model-derived, not objective fact).
- **Privacy Safeguards:** Zero names, emails, or phone numbers collected; anonymous IDs only; aggregate groups with `n < 5` automatically suppressed.
- **12-View Interactive Streamlit Dashboard:** Every chart, KPI card, and insight strictly reflects the active sidebar filters.
- **Optional Local Simulated Live Poll:** Validates, timestamps, prevents accidental duplicate submissions, stores locally in CSV, and updates demo charts immediately (clearly labeled local simulation).
- **Multi-Format Exports:** Multi-sheet Excel workbook (`.xlsx`), Markdown (`.md`), standalone HTML (`.html`), and CSV summaries.
- **24 Automated Pytest Tests (100% passing)** covering core pipelines and edge cases.

---

## Technology Stack (Option B — Preferred Intermediate)

| Layer | Technologies |
| --- | --- |
| Core Language | Python 3.12+ (tested on Python 3.13.18) |
| Data Processing | Pandas, NumPy, OpenPyXL |
| Visualization | Plotly (interactive UI), Matplotlib, Seaborn, WordCloud |
| Statistics & Text | SciPy, Scikit-learn (optional), offline curated stopwords & lexicon |
| Web Dashboard | Streamlit (custom CSS theme + `.streamlit/config.toml`) |
| Testing & Docs | Pytest, Python-pptx, Playwright (automated screenshot verification) |

Runs **100% locally on CPU** after dependency installation — no GPU, no paid APIs, no external databases required.

---

## Actual Verified Results (Default Synthetic Survey)

> **Dataset Notice:** *Student Technology and Learning Tool Preference Survey (Synthetic Demo)* — fixed random seed `42`, zero real PII.

### Data Cleaning Audit
| Metric | Result |
| --- | ---: |
| Raw input rows (incl. controlled defects) | **618** |
| Cleaned unique respondents | **600** |
| Duplicates removed | **18** |
| Standardized cells (casing / whitespace / aliases) | **94** |
| Invalid ratings flagged & set to `NaN` | **14** |
| Unparseable non-empty timestamps flagged | **3** |

### Survey Highlights (All 600 Filtered Respondents)
- **Q1 Single-Choice (`n = 594` valid; `6` missing excluded):** Python **237 (39.90%)**, Excel **143 (24.07%)**, Power BI **103 (17.34%)**, Tableau **66 (11.11%)**, R **45 (7.58%)**.
- **Q2 Multiple-Select (`n = 600` valid respondents; `1,614` total selections):** YouTube Tutorials **64.83%**, Online Courses **53.17%**, Practice Projects **48.50%**, Official Documentation **39.83%**, Interactive Notebooks **35.50%**, Study Groups **27.17%** *(sums to 269.0% because respondents can select multiple options)*.
- **Q3 Yes / No (`n = 592` valid; `8` missing excluded):** Yes **469 (79.22%)**, No **123 (20.78%)**.
- **Q4 Likert Satisfaction (1–5, `n = 585`):** Mean **3.87**, Median **4.0**, Std Dev **1.06**, Top-2-Box (4–5) **70.77%**.
- **Q5 Recommendation (0–10, `n = 580`):** Mean **6.86**.
- **Q6 Open-Text Feedback (`n = 509` non-empty; `91` blank excluded):** Avg length **98.2 chars**, Top words: `help (94)`, `practice (91)`, `datasets (86)`, `better (80)`, `charts (77)`, `clear (77)`.
- **Chi-Square (`study_track` vs `preferred_tool`):** χ² = **223.17**, p < **0.0001**, Cramér's V = **0.3065** (moderate-to-large association).
- **Kruskal-Wallis (`satisfaction_rating` by `region`):** H = **11.56**, p = **0.0209**.

---

## Dashboard Screenshots (Genuine Captures)

| Multiple-Choice Analysis | Yes / No Analysis |
| --- | --- |
| ![Multiple Choice](images/screenshots/05_multiple_choice_analysis.png) | ![Yes No](images/screenshots/06_yes_no_analysis.png) |

| Regional & Demographic Comparison | Feedback Word Cloud & Keywords |
| --- | --- |
| ![Regional](images/screenshots/08_regional_comparison.png) | ![Feedback](images/screenshots/11_feedback_wordcloud.png) |

| Insights & Exportable Reports | Data Quality Audit Report |
| --- | --- |
| ![Insights](images/screenshots/13_insights_page.png) | ![Quality](images/screenshots/04_data_quality_report.png) |

*All 15 genuine screenshots live in `images/screenshots/`. All 14 static high-DPI PNG charts live in `outputs/charts/` and `images/graphs/`.*

---

## Windows Quick Start (PowerShell, Python 3.12)

```powershell
# 1. Check Python version
py -3.12 --version

# 2. (Optional) Create & activate virtual environment
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install dependencies
py -3.12 -m pip install -r requirements.txt

# 4. Run end-to-end pipeline (generate -> clean -> 14 charts -> reports)
py -3.12 scripts\run_pipeline.py

# 5. Launch interactive Streamlit dashboard
py -3.12 -m streamlit run app\main.py

# 6. Run automated Pytest suite (24 tests)
py -3.12 -m pytest tests\ -v
```
Or simply double-click **`run_project.bat`** on Windows.

---

## Repository Structure

```text
Poll-Results-Visualizer/
├── app/                     # Streamlit UI (12 views, custom CSS theme, session state)
├── src/                     # Core modular ETL, analysis, stats, text, viz, insights, reports
│   ├── data_generation/     # Reproducible synthetic generator + sample files
│   ├── importers/           # CSV, Excel, Google Forms auto-detector & column mapping
│   ├── validation/          # Missing, duplicate, scale & timestamp audit
│   ├── preprocessing/       # Canonical cleaner preserving partial valid responses
│   ├── analysis/            # Reusable 6-question-type aggregator + n>=5 suppression
│   ├── statistics/          # Wilson CIs, Chi-square, Kruskal-Wallis
│   ├── text_analysis/       # Stopwords, unigrams, bigrams, WordCloud, lexicon sentiment
│   ├── visualization/       # Interactive Plotly + 14 static Matplotlib/Seaborn PNGs
│   ├── insights/            # Rule-based structured insights engine
│   └── reports/             # Excel, Markdown, HTML & CSV report exporters
├── data/                    # raw/, processed/, sample/ datasets
├── notebooks/               # 01_poll_results_eda.ipynb reproducible walkthrough
├── outputs/                 # charts/ (14 PNGs) & reports/ (XLSX/MD/HTML/CSV)
├── images/                  # screenshots/ (15 genuine captures) & graphs/ (14 PNGs)
├── docs/                    # 12 technical, installation, testing & interview docs
├── presentations/           # 21-slide Poll_Results_Visualizer_Presentation.pptx
├── tests/                   # 24 automated Pytest tests
├── scripts/                 # run_pipeline.py, generate_presentation.py, capture_screenshots.py
├── requirements.txt
├── run_project.bat
├── LICENSE                  # Custom All Rights Reserved — Copyright (c) 2026 Mohammad Tashfeen
└── README.md
```

---

## Documentation Index
- [`docs/PROJECT_OVERVIEW.md`](docs/PROJECT_OVERVIEW.md) — Objectives, 10 key questions, industry relevance
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — Text architecture diagram & module responsibilities
- [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md) — Field specs across wide, long & catalog tables
- [`docs/DATA_PROCESSING.md`](docs/DATA_PROCESSING.md) — Cleaning rules & improvements over naive scripts
- [`docs/ANALYTICS_METHODOLOGY.md`](docs/ANALYTICS_METHODOLOGY.md) — Denominator rules & statistical tests
- [`docs/TEXT_ANALYSIS.md`](docs/TEXT_ANALYSIS.md) — WordCloud & heuristic lexicon sentiment disclosure
- [`docs/INSTALLATION_GUIDE.md`](docs/INSTALLATION_GUIDE.md) — Copy-paste Windows PowerShell guide
- [`docs/TESTING_REPORT.md`](docs/TESTING_REPORT.md) — Full Pytest 24/24 & visual verification report
- [`docs/TROUBLESHOOTING.md`](docs/TROUBLESHOOTING.md) — Common errors & fixes
- [`docs/INTERVIEW_PREPARATION.md`](docs/INTERVIEW_PREPARATION.md) — 10 Q&As, HR & technical pitches
- [`docs/GITHUB_AND_PORTFOLIO_GUIDE.md`](docs/GITHUB_AND_PORTFOLIO_GUIDE.md) — Git commands, Resume, LinkedIn & Instagram copy
- [`docs/PRESENTATION_SCRIPT_AND_EXPLANATIONS.md`](docs/PRESENTATION_SCRIPT_AND_EXPLANATIONS.md) — 3-min demo script & viva tips

---

## Limitations & Responsible Use
- The default dataset is **synthetic** and does not represent any real student cohort, market share, or public election outcome.
- Correlation and Chi-square significance do not prove causation.
- Lexicon-based sentiment labels are offline heuristic estimates, not verified human opinions.
- Independent student/portfolio project — no affiliation, partnership, or integration is claimed with Google, SurveyMonkey, Qualtrics, YouGov, Pew Research, or Nielsen.

---

## License & Author

**Developed by Mohammad Tashfeen**  
Copyright (c) 2026 Mohammad Tashfeen. All Rights Reserved. See [`LICENSE`](LICENSE) for terms.

## ☁️ Render deployment (Free)

The dashboard can be hosted as a Python Streamlit web service on Render:

- Runtime: Python
- Python version: `3.12.8` (pinned in `.python-version`)
- Root directory: repository root
- Build command: `pip install -r requirements.txt`
- Start command: `streamlit run app/main.py --server.address 0.0.0.0 --server.port $PORT --server.headless true`
- Plan: Free
- Region: Singapore
- Health check: `/_stcore/health`

The bundled synthetic survey data is included in the repository, so the default dashboard can load without running the data-generation pipeline first. The optional Local Simulated Poll writes submissions to a local CSV file. On Render Free, the filesystem is ephemeral; those simulated submissions can be lost when the service restarts or redeploys. This feature remains a classroom/demo simulation, not a persistent public voting system. Uploaded datasets are held in the active Streamlit session.

Render Free services may spin down after inactivity and take time to start again when visited.
