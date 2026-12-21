"""Comprehensive automated Pytest suite covering all 24 required test areas."""

from __future__ import annotations

import io
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.analysis.poll_analyzer import (
    analyze_group_comparison,
    analyze_multiple_select,
    analyze_rating,
    analyze_rating_by_group,
    analyze_single_choice,
    analyze_trends,
    analyze_yes_no,
    get_overview_kpis,
)
from src.config import EXCEL_SAMPLE_XLSX, GOOGLE_FORMS_SAMPLE_CSV, QUICK_DEMO_CSV
from src.data_generation.generator import build_question_catalog, wide_to_long
from src.importers.file_importer import (
    apply_column_mapping,
    build_dynamic_catalog,
    detect_column_mapping,
    is_google_forms_format,
    load_survey_file,
    validate_upload_extension,
)
from src.insights.insights_engine import generate_insights
from src.preprocessing.cleaner import (
    clean_feedback_text,
    clean_survey_dataframe,
    standardize_category,
)
from src.reports.report_exporter import (
    build_excel_report_bytes,
    build_html_report,
    build_markdown_report,
)
from src.statistics.stats_engine import (
    chi_square_association_test,
    kruskal_wallis_rating_test,
    wilson_confidence_interval,
)
from src.text_analysis.feedback_analyzer import (
    WORDCLOUD_AVAILABLE,
    analyze_feedback,
    classify_sentiment_lexicon,
    extract_non_empty_comments,
    generate_wordcloud_object,
)
from src.validation.validator import (
    audit_missing_values,
    detect_duplicates,
    detect_invalid_ratings,
    detect_invalid_timestamps,
    validate_dataset,
)


# 1. Synthetic dataset generation
def test_01_synthetic_dataset_generation(raw_sample_df):
    assert len(raw_sample_df) == 138  # 120 unique + 18 injected duplicates
    assert raw_sample_df["respondent_id"].nunique() == 120
    # Ensure no PII columns exist
    forbidden = {"name", "full_name", "email", "phone", "mobile", "address"}
    assert forbidden.isdisjoint({c.lower() for c in raw_sample_df.columns})


# 2. Question structure & long format conversion
def test_02_question_structure(catalog_df, cleaned_sample_pair):
    clean_df, _ = cleaned_sample_pair
    expected_types = {"single_choice", "multiple_select", "yes_no", "likert", "numeric_rating", "open_text"}
    assert expected_types.issubset(set(catalog_df["question_type"].tolist()))
    long_df = wide_to_long(clean_df.head(5), catalog_df)
    assert len(long_df) == 5 * len(catalog_df)
    assert {"question_id", "question_text", "question_type", "response_id"}.issubset(long_df.columns)


# 3. CSV import (including Google Forms format detection)
def test_03_csv_import_and_google_forms():
    df, meta = load_survey_file(GOOGLE_FORMS_SAMPLE_CSV)
    assert not df.empty
    assert meta["extension"] == ".csv"
    assert is_google_forms_format(df.columns.tolist()) is True
    assert meta["format_detected"] == "Google Forms CSV"


# 4. Excel import
def test_04_excel_import():
    df, meta = load_survey_file(EXCEL_SAMPLE_XLSX, sheet_name="Survey_Responses")
    assert len(df) == 200
    assert meta["extension"] == ".xlsx"
    assert "Survey_Responses" in meta["sheet_names"]


# 5. Column mapping & missing optional columns
def test_05_column_mapping_and_optional_cols():
    df = pd.DataFrame({
        "Date": ["2026-10-01", "2026-10-02"],
        "Answer": ["Python", "Excel"],
        "Rating": [5, 4],
    })
    mapping = detect_column_mapping(df.columns.tolist())
    assert mapping["timestamp"] == "Date"
    assert mapping["preferred_tool"] == "Answer"
    assert mapping["satisfaction_rating"] == "Rating"
    assert mapping["feedback_text"] is None

    mapped = apply_column_mapping(df, mapping)
    assert {"respondent_id", "timestamp", "preferred_tool", "satisfaction_rating"}.issubset(mapped.columns)
    clean_df, _ = clean_survey_dataframe(mapped, build_dynamic_catalog(mapped))
    assert len(clean_df) == 2
    # KPIs must not crash when optional feedback/region columns are absent
    kpis = get_overview_kpis(clean_df)
    assert kpis["total_respondents"] == 2
    assert kpis["feedback_count"] == 0


# 6. Data validation
def test_06_data_validation(raw_sample_df, catalog_df):
    audit = validate_dataset(raw_sample_df, catalog_df)
    assert audit["is_valid"] is True
    assert audit["duplicate_report"]["exact_duplicate_rows"] > 0
    assert len(audit["warnings"]) > 0


# 7. Duplicate detection & removal
def test_07_duplicate_detection(cleaned_sample_pair):
    clean_df, report = cleaned_sample_pair
    assert report["duplicates_removed"] == 18
    assert clean_df["respondent_id"].nunique() == 120
    assert detect_duplicates(clean_df)["exact_duplicate_rows"] == 0


# 8. Missing-value handling (preserves valid closed-ended rows)
def test_08_missing_value_handling():
    df = pd.DataFrame({
        "respondent_id": ["R1", "R2", "R3"],
        "preferred_tool": ["Python", np.nan, np.nan],
        "overall_satisfied": ["Yes", "No", np.nan],
        "satisfaction_rating": [5, 3, np.nan],
        "feedback_text": [np.nan, "Good", np.nan],
    })
    clean_df, report = clean_survey_dataframe(df)
    # R1 kept even though feedback blank; R2 kept even though preferred_tool missing; R3 removed (all Qs missing)
    assert list(clean_df["respondent_id"]) == ["R1", "R2"]
    assert report["records_missing_all_questions_removed"] == 1
    miss_df = audit_missing_values(clean_df)
    assert not miss_df.empty


# 9. Text cleaning & canonical option standardization (Power BI != Power Bi, NaN != "nan")
def test_09_text_and_category_cleaning():
    from src.config import TOOL_CANONICAL_MAP

    val, changed = standardize_category("power-bi", TOOL_CANONICAL_MAP)
    assert val == "Power BI" and changed is True
    val2, _ = standardize_category(" PowerBi ", TOOL_CANONICAL_MAP)
    assert val2 == "Power BI"
    val3, _ = standardize_category("  PYTHON  ", TOOL_CANONICAL_MAP)
    assert val3 == "Python"

    assert clean_feedback_text(np.nan) == ""
    assert clean_feedback_text("nan") == ""
    assert clean_feedback_text("  Great   charts!  ") == "Great charts!"


# 10. Timestamp conversion & invalid timestamp detection
def test_10_timestamp_conversion():
    df = pd.DataFrame({
        "respondent_id": ["R1", "R2", "R3"],
        "timestamp": ["2026-10-01 10:00:00", "invalid-date", ""],
        "preferred_tool": ["Python", "Excel", "R"],
    })
    inv_ts = detect_invalid_timestamps(df, "timestamp")
    assert len(inv_ts) == 2
    clean_df, report = clean_survey_dataframe(df)
    assert report["invalid_timestamps_flagged"] == 1
    assert pd.notna(clean_df.loc[0, "timestamp"])
    assert pd.isna(clean_df.loc[1, "timestamp"])


# 11. Rating validation (no silent coercion of out-of-range scores)
def test_11_rating_validation():
    df = pd.DataFrame({
        "respondent_id": ["R1", "R2", "R3", "R4", "R5"],
        "preferred_tool": ["Python"] * 5,
        "satisfaction_rating": [5, 0, 6, "four", 3],
    })
    inv = detect_invalid_ratings(df, "satisfaction_rating", 1, 5)
    assert len(inv) == 3
    clean_df, report = clean_survey_dataframe(df)
    assert report["invalid_ratings_flagged"] == 3
    assert clean_df["satisfaction_rating"].notna().sum() == 2
    assert set(clean_df["satisfaction_rating"].dropna().astype(int).tolist()) == {3, 5}


# 12. Single-choice counting & denominator excludes missing
def test_12_single_choice_counting():
    df = pd.DataFrame({
        "preferred_tool": ["Python", "Python", "Excel", "R", np.nan],
    })
    res = analyze_single_choice(df, "preferred_tool")
    assert res["valid_count"] == 4
    assert res["missing_count"] == 1
    assert res["top_option"]["option"] == "Python"
    assert res["top_option"]["percentage"] == 50.0  # 2/4, NOT 2/5!
    assert abs(res["summary_df"]["percentage"].sum() - 100.0) < 0.01


# 13. Multiple-select counting (explicit respondent denominator, may exceed 100%)
def test_13_multiple_select_counting():
    df = pd.DataFrame({
        "learning_resources": [
            "YouTube Tutorials|Online Courses",
            "YouTube Tutorials|Practice Projects|Online Courses",
            "YouTube Tutorials|YouTube Tutorials",  # duplicate inside single respondent must NOT double-count!
            np.nan,
        ]
    })
    res = analyze_multiple_select(df, "learning_resources")
    assert res["valid_respondents"] == 3
    assert res["missing_count"] == 1
    assert res["total_selections"] == 6
    yt_row = res["summary_df"][res["summary_df"]["option"] == "YouTube Tutorials"].iloc[0]
    assert int(yt_row["selections"]) == 3
    assert float(yt_row["pct_of_respondents"]) == 100.0
    assert res["pct_of_respondents_sum"] > 100.0


# 14. Yes/No percentages
def test_14_yes_no_percentages():
    df = pd.DataFrame({"overall_satisfied": ["Yes", "Yes", "Yes", "No", np.nan, "Invalid"]})
    yn = analyze_yes_no(df, "overall_satisfied")
    assert yn["valid_count"] == 4
    assert yn["yes_count"] == 3
    assert yn["no_count"] == 1
    assert yn["yes_pct"] == 75.0
    assert yn["no_pct"] == 25.0


# 15. Satisfaction calculations
def test_15_satisfaction_calculations():
    df = pd.DataFrame({"satisfaction_rating": [1, 2, 4, 4, 5, np.nan, 99]})
    sat = analyze_rating(df, "satisfaction_rating", 1, 5, is_likert=True)
    assert sat["valid_count"] == 5
    assert sat["mean"] == 3.2
    assert sat["median"] == 4.0
    assert sat["top_two_box_pct"] == 60.0
    assert sat["bottom_two_box_pct"] == 40.0


# 16. Regional comparison & privacy suppression
def test_16_regional_comparison_and_privacy():
    df = pd.DataFrame({
        "region": ["North"] * 6 + ["Tiny"] * 3,
        "preferred_tool": ["Python"] * 4 + ["Excel"] * 2 + ["R"] * 3,
        "satisfaction_rating": [4, 5, 4, 3, 4, 5, 2, 2, 3],
    })
    comp = analyze_group_comparison(df, "region", "preferred_tool", min_group_size=5)
    assert "Tiny" in comp["suppressed_groups"]
    assert "Tiny" not in comp["crosstab_counts"].index
    assert "North" in comp["crosstab_counts"].index

    r_grp, sup = analyze_rating_by_group(df, "region", "satisfaction_rating", min_group_size=5)
    assert "Tiny" in sup
    assert list(r_grp["region"]) == ["North"]


# 17. Demographic comparison & Chi-square test
def test_17_demographic_comparison_and_stats(cleaned_sample_pair):
    clean_df, _ = cleaned_sample_pair
    comp = analyze_group_comparison(clean_df, "study_track", "preferred_tool")
    assert not comp["crosstab_pct"].empty
    chi = chi_square_association_test(clean_df, "study_track", "preferred_tool")
    assert chi["valid"] is True
    assert 0.0 <= chi["p_value"] <= 1.0
    kw = kruskal_wallis_rating_test(clean_df, "region", "satisfaction_rating")
    assert kw["valid"] is True
    ci = wilson_confidence_interval(40, 100)
    assert ci["lower_pct"] < 40.0 < ci["upper_pct"]


# 18. Time-based aggregation (daily, weekly, monthly)
def test_18_time_based_aggregation(cleaned_sample_pair):
    clean_df, _ = cleaned_sample_pair
    daily = analyze_trends(clean_df, freq="D")
    weekly = analyze_trends(clean_df, freq="W")
    monthly = analyze_trends(clean_df, freq="ME")
    assert daily["responses"].sum() == weekly["responses"].sum() == monthly["responses"].sum()
    assert len(monthly) >= 2


# 19. Feedback processing (no "nan" tokens, valid length stats)
def test_19_feedback_processing():
    df = pd.DataFrame({
        "respondent_id": ["R1", "R2", "R3"],
        "feedback_text": ["Great clear tutorials and helpful datasets!", np.nan, "Confusing error messages and slow"],
    })
    comments = extract_non_empty_comments(df)
    assert len(comments) == 2
    res = analyze_feedback(df)
    assert res["valid_comments"] == 2
    assert res["empty_comments"] == 1
    assert "nan" not in res["top_words_df"]["word"].tolist()
    assert classify_sentiment_lexicon("not good")["sentiment_label"] == "Negative"


# 20. Word-cloud generation
def test_20_wordcloud_generation(cleaned_sample_pair):
    clean_df, _ = cleaned_sample_pair
    comments = extract_non_empty_comments(clean_df)
    if WORDCLOUD_AVAILABLE:
        wc = generate_wordcloud_object(comments, width=400, height=200)
        assert wc is not None
    else:
        pytest.skip("wordcloud optional dependency not installed")


# 21. Insights generation & filter responsiveness
def test_21_insights_and_filter_changes(cleaned_sample_pair):
    clean_df, _ = cleaned_sample_pair
    full_insights = generate_insights(clean_df)
    assert len(full_insights) >= 5
    # Verify results change when data is filtered
    py_only = clean_df[clean_df["preferred_tool"] == "Python"]
    py_kpis = get_overview_kpis(py_only)
    full_kpis = get_overview_kpis(clean_df)
    assert py_kpis["total_respondents"] < full_kpis["total_respondents"]
    assert py_kpis["most_popular_option"] == "Python"
    assert py_kpis["most_popular_pct"] == 100.0


# 22. Report export (Excel, Markdown, HTML)
def test_22_report_export(cleaned_sample_pair, catalog_df):
    clean_df, report = cleaned_sample_pair
    xlsx = build_excel_report_bytes(clean_df, catalog_df, report)
    assert len(xlsx) > 5000
    assert xlsx[:2] == b"PK"  # valid zip/OOXML signature

    md = build_markdown_report(clean_df, catalog_df, report)
    assert "Poll Results Visualizer" in md
    assert "Mohammad Tashfeen" in md

    html = build_html_report(clean_df, catalog_df, report)
    assert "<html" in html and "Mohammad Tashfeen" in html


# 23. Empty-data handling (must never crash)
def test_23_empty_data_handling(catalog_df):
    empty_df = pd.DataFrame()
    assert get_overview_kpis(empty_df, catalog_df)["total_respondents"] == 0
    assert analyze_single_choice(empty_df, "preferred_tool")["valid_count"] == 0
    assert analyze_multiple_select(empty_df, "learning_resources")["valid_respondents"] == 0
    assert analyze_yes_no(empty_df, "overall_satisfied")["valid_count"] == 0
    assert analyze_rating(empty_df, "satisfaction_rating")["valid_count"] == 0
    assert analyze_trends(empty_df, freq="D").empty
    assert analyze_feedback(empty_df)["valid_comments"] == 0
    assert generate_insights(empty_df)[0]["valid_n"] == 0
    clean_empty, _ = clean_survey_dataframe(empty_df)
    assert clean_empty.empty


# 24. Invalid-file handling
def test_24_invalid_file_handling():
    ok, msg = validate_upload_extension("malware.exe")
    assert ok is False
    assert "Unsupported" in msg

    with pytest.raises(ValueError, match="empty"):
        load_survey_file(io.BytesIO(b""), filename="empty.csv")

    with pytest.raises(ValueError, match="Unsupported"):
        load_survey_file(io.BytesIO(b"abc"), filename="notes.pdf")

    with pytest.raises(ValueError, match="not found"):
        load_survey_file(Path("/nonexistent/missing_poll.csv"))
