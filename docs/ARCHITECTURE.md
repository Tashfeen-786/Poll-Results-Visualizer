# System Architecture — Poll Results Visualizer

**Developed by Mohammad Tashfeen**

## High-Level Pipeline Diagram

```text
+---------------------------------------------------------------+
|                         INPUT LAYER                           |
|  Synthetic Generator (seed=42) | CSV | Excel | Google Forms   |
+-------------------------------+-------------------------------+
                                |
                                v
+---------------------------------------------------------------+
|              IMPORT & VALIDATION (src/importers,              |
|                       src/validation)                         |
|  Extension Check -> Encoding Detection -> Column Alias Map    |
|  Missing Audit | Duplicate Detection | Scale & Date Checks    |
+-------------------------------+-------------------------------+
                                |
                                v
+---------------------------------------------------------------+
|           PREPROCESSING PIPELINE (src/preprocessing)          |
|  Deduplicate -> Canonical Option Maps -> Rating Validation    |
|  Timestamp Parsing -> Date Features -> NaN-safe Text Cleaning |
+-------------------------------+-------------------------------+
                                |
                                v
+---------------------------------------------------------------+
|                  ANALYTICS & MODELING LAYER                   |
|  src/analysis/poll_analyzer.py  (6 question types, n>=5 rule) |
|  src/statistics/stats_engine.py (Wilson CI, Chi², Kruskal-W)  |
|  src/text_analysis/feedback_analyzer.py (Words, N-grams, WC)  |
|  src/insights/insights_engine.py (Rule-based structured cards)|
+-------------------------------+-------------------------------+
                                |
                                v
+---------------------------------------------------------------+
|                 VISUALIZATION & EXPORT LAYER                  |
|  src/visualization/plotly_charts.py (Interactive UI figures)  |
|  src/visualization/static_charts.py (14 PNGs in outputs/)     |
|  src/reports/report_exporter.py (XLSX | MD | HTML | CSV)      |
+-------------------------------+-------------------------------+
                                |
                                v
+---------------------------------------------------------------+
|            PRESENTATION LAYER (app/main.py + 12 views)        |
|  Overview | Import | Explorer | MCQ/Multi | Yes/No | Rating   |
|  Regional/Demo | Trends | Text Feedback | Insights | Live Sim |
+---------------------------------------------------------------+
```

## Module Responsibilities
- `src/config.py`: Central paths, canonical normalization maps, column aliases, color palettes, stopwords, sentiment lexicon, `MIN_GROUP_SIZE = 5`.
- `src/data_generation/generator.py`: Fixed-seed synthetic survey creator + controlled raw defects + Google Forms/Excel/Quick Demo samples + wide-to-long transformer.
- `src/importers/file_importer.py`: Safe CSV/Excel reader, Google Forms heuristic detector, fuzzy alias matcher, dynamic question catalog builder.
- `src/validation/validator.py`: Audits missing critical vs optional fields, duplicates, out-of-range/non-numeric ratings, and invalid timestamps.
- `src/preprocessing/cleaner.py`: Pandas/NumPy cleaner that preserves valid closed-ended responses and never mutates missing text into `"nan"`.
- `src/analysis/poll_analyzer.py`: Denominator-aware aggregation for single-choice, multiple-select, Yes/No, Likert, numeric rating, group comparisons (with small-group suppression), and time trends.
- `src/statistics/stats_engine.py`: Wilson 95% confidence intervals, Chi-square test (with expected-frequency & Cramér's V checks), and non-parametric Kruskal-Wallis H-test.
- `src/text_analysis/feedback_analyzer.py`: Offline text normalization, stopword removal, unigrams, bigrams, length stats, optional WordCloud, and transparent heuristic lexicon sentiment.
- `src/visualization/`: Dual Plotly (interactive web) and Matplotlib/Seaborn (static PNG) chart builders.
- `src/insights/insights_engine.py`: Rule-based generator separating Finding, Interpretation, Possible Explanation, Recommendation, and Context.
- `src/reports/report_exporter.py`: Multi-sheet Excel, Markdown, standalone HTML, and CSV summary exporters.
- `app/`: Custom-themed Streamlit multi-view application with global filters and guest/demo mode (`Mohammad Tashfeen`).
