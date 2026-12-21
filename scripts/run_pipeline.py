"""End-to-end reproducible data pipeline for Poll Results Visualizer.

Executes:
  1. Synthetic dataset & sample files generation (fixed seed = 42)
  2. Validation & data-quality audit on raw data
  3. Data cleaning & preprocessing pipeline
  4. Saving cleaned wide, long, and JSON audit report
  5. Generating all 14 static Matplotlib/Seaborn/WordCloud PNG charts
  6. Generating Excel, Markdown, HTML, and CSV analytical reports
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.analysis.poll_analyzer import (
    analyze_multiple_select,
    analyze_rating,
    analyze_single_choice,
    analyze_yes_no,
    get_overview_kpis,
)
from src.data_generation.generator import generate_all_datasets
from src.preprocessing.cleaner import clean_survey_dataframe, save_processed_outputs
from src.reports.report_exporter import save_all_reports
from src.statistics.stats_engine import chi_square_association_test, kruskal_wallis_rating_test
from src.text_analysis.feedback_analyzer import analyze_feedback
from src.visualization.static_charts import generate_all_static_charts


def main() -> None:
    print("=" * 64)
    print("POLL RESULTS VISUALIZER — END-TO-END PIPELINE")
    print("=" * 64)

    print("\n[1/5] Generating synthetic raw & sample datasets...")
    raw_wide, raw_long, catalog_df = generate_all_datasets(n_respondents=600)
    print(f"      Raw wide shape: {raw_wide.shape}")
    print(f"      Raw long shape: {raw_long.shape}")
    print(f"      Questions in catalog: {len(catalog_df)}")

    print("\n[2/5] Running data cleaning & preprocessing pipeline...")
    clean_df, report = clean_survey_dataframe(raw_wide, catalog_df)
    paths = save_processed_outputs(clean_df, report, catalog_df)
    print(f"      Raw rows: {report['raw_rows']} -> Cleaned rows: {report['cleaned_rows']}")
    print(f"      Duplicates removed: {report['duplicates_removed']}")
    print(f"      Standardized cells: {report['standardized_cells']}")
    print(f"      Invalid ratings flagged & set NaN: {report['invalid_ratings_flagged']}")
    print(f"      Invalid timestamps flagged: {report['invalid_timestamps_flagged']}")
    print(f"      Saved cleaned wide CSV: {paths['clean_wide_csv']}")

    print("\n[3/5] Key analytical results:")
    kpis = get_overview_kpis(clean_df, catalog_df)
    for k, v in kpis.items():
        print(f"      {k}: {v}")

    mc = analyze_single_choice(clean_df, "preferred_tool")
    print("\n      Q1 Single-Choice:")
    print(mc["summary_df"].to_string(index=False))

    ms = analyze_multiple_select(clean_df, "learning_resources")
    print(f"\n      Q2 Multiple-Select (valid resp={ms['valid_respondents']}, total selections={ms['total_selections']}):")
    print(ms["summary_df"].to_string(index=False))

    yn = analyze_yes_no(clean_df, "overall_satisfied")
    print(f"\n      Q3 Yes/No: Yes={yn['yes_count']} ({yn['yes_pct']}%), No={yn['no_count']} ({yn['no_pct']}%)")

    sat = analyze_rating(clean_df, "satisfaction_rating", 1, 5, is_likert=True)
    print(f"\n      Q4 Likert (1-5): Mean={sat['mean']}, Median={sat['median']}, Std={sat['std']}, Top2={sat['top_two_box_pct']}%")

    chi = chi_square_association_test(clean_df, "study_track", "preferred_tool")
    print(f"\n      Chi-square (study_track vs preferred_tool): chi2={chi.get('chi2_statistic')}, p={chi.get('p_value')}, V={chi.get('cramers_v')}")

    kw = kruskal_wallis_rating_test(clean_df, "region", "satisfaction_rating")
    print(f"      Kruskal-Wallis (satisfaction_rating by region): H={kw.get('h_statistic')}, p={kw.get('p_value')}")

    fb = analyze_feedback(clean_df, "feedback_text", top_n_words=8)
    print(f"      Feedback: {fb['valid_comments']} non-empty, {fb['empty_comments']} blank, avg len={fb['avg_char_length']} chars")
    print("      Top keywords:", ", ".join(f"{r['word']}({int(r['frequency'])})" for _, r in fb["top_words_df"].iterrows()))

    print("\n[4/5] Generating all 14 static Matplotlib/Seaborn/WordCloud charts...")
    chart_paths = generate_all_static_charts(clean_df, catalog_df)
    print(f"      Generated {len(chart_paths)} charts in outputs/charts/ and images/graphs/.")

    print("\n[5/5] Exporting Excel, Markdown, HTML & CSV analytical reports...")
    report_paths = save_all_reports(clean_df, catalog_df, report)
    for key, p in report_paths.items():
        print(f"      {key}: {p}")

    print("\nPipeline completed successfully!")


if __name__ == "__main__":
    main()
