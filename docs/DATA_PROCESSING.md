# Data Processing & Cleaning Pipeline

**Developed by Mohammad Tashfeen**

## Improvements Over Naive Reference Scripts
The source PDF's example snippets contain several common survey-analysis pitfalls. This implementation fixes each one systematically:

| Pitfall in Naive Script | Fix Implemented in `src/preprocessing/cleaner.py` |
| --- | --- |
| `.str.title()` turns `"Power BI"` into `"Power Bi"` and `"R"` / `"SQL"` oddly | Canonical lookup maps (`TOOL_CANONICAL_MAP`, `YES_NO_CANONICAL_MAP`, `REGION_CANONICAL_MAP`, `RESOURCE_CANONICAL_MAP`) |
| `df['Feedback'].astype(str).apply(len)` turns missing values into `"nan"` (length 3) | Dedicated `clean_feedback_text()` returns `""` for NaN/null strings; `feedback_length = 0`, stored text = `NaN` |
| `WordCloud.generate(' '.join(df['Feedback'].astype(str)))` plots `"nan"` | `extract_non_empty_comments()` removes NaN, empty, and null-marker strings first |
| `dropna(subset=['Preferred Tool', 'Satisfaction'])` discards valid answers to other questions | Only removes a respondent row if **all** question columns are missing |
| `pd.to_datetime()` without `errors='coerce'` crashes on dirty dates | `errors='coerce', format='mixed'` flags unparseable entries without crashing |
| Invalid ratings (e.g., `0`, `6`, `99`, `"four"`) silently kept or clamped | Flagged in audit table and converted to `NaN` — never fabricated into valid scores |
| Streamlit line chart used unfiltered `df` instead of `filtered_df` | Every chart, KPI card, and insight strictly receives `filtered_df` |

## Actual Pipeline Run Results (`scripts/run_pipeline.py`)
- Raw wide input rows: **618** (600 unique + 18 controlled duplicate rows)
- Cleaned respondent rows: **600**
- Exact & ID duplicates removed: **18**
- Standardized cells (whitespace, casing, aliases): **94**
- Invalid / out-of-range ratings flagged & set to `NaN`: **14** (8 Likert + 6 numeric recommendation)
- Unparseable non-empty timestamps flagged: **3** (plus 1 blank timestamp audited as missing)
- Rows removed because all questions were missing: **0**
