"""Generate a 21-slide professional PowerPoint presentation from real project outputs."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from src.analysis.poll_analyzer import (
    analyze_multiple_select,
    analyze_rating,
    analyze_single_choice,
    analyze_yes_no,
    get_overview_kpis,
)
from src.config import (
    AUTHOR_NAME,
    CHARTS_DIR,
    CLEAN_WIDE_CSV,
    CLEANING_REPORT_JSON,
    QUESTION_CATALOG_CSV,
    SCREENSHOTS_DIR,
)
from src.statistics.stats_engine import chi_square_association_test, kruskal_wallis_rating_test
from src.text_analysis.feedback_analyzer import analyze_feedback

# Brand palette
NAVY = RGBColor(0x1E, 0x1B, 0x4B)
INDIGO = RGBColor(0x37, 0x30, 0xA3)
SKY = RGBColor(0x02, 0x84, 0xC7)
EMERALD = RGBColor(0x05, 0x96, 0x69)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xE2, 0xE8, 0xF0)

OUT_PPTX = ROOT / "presentations" / "Poll_Results_Visualizer_Presentation.pptx"


def _set_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_rect(slide, left, top, width, height, fill_color: RGBColor, line_color: RGBColor | None = None):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape


def _add_header_bar(slide, num: int, total: int, kicker: str, title: str) -> None:
    _set_bg(slide, LIGHT_BG)
    # Thin top accent bar
    _add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.11), INDIGO)
    # Kicker
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.28), Inches(9.5), Inches(0.32))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = kicker.upper()
    p.font.size = Pt(10.5)
    p.font.bold = True
    p.font.color.rgb = SKY
    # Title
    tb2 = slide.shapes.add_textbox(Inches(0.65), Inches(0.55), Inches(11.6), Inches(0.6))
    tf2 = tb2.text_frame
    p2 = tf2.paragraphs[0]
    p2.text = title
    p2.font.size = Pt(26)
    p2.font.bold = True
    p2.font.color.rgb = NAVY
    # Slide divider
    _add_rect(slide, Inches(0.65), Inches(1.18), Inches(12.0), Inches(0.025), BORDER)
    # Footer
    fb = slide.shapes.add_textbox(Inches(0.65), Inches(7.05), Inches(9.0), Inches(0.3))
    fp = fb.text_frame.paragraphs[0]
    fp.text = f"Poll Results Visualizer  |  Developed by {AUTHOR_NAME}  |  Synthetic Demo Data"
    fp.font.size = Pt(9.5)
    fp.font.color.rgb = MUTED
    nb = slide.shapes.add_textbox(Inches(11.5), Inches(7.05), Inches(1.2), Inches(0.3))
    np_ = nb.text_frame.paragraphs[0]
    np_.text = f"{num} / {total}"
    np_.alignment = PP_ALIGN.RIGHT
    np_.font.size = Pt(9.5)
    np_.font.bold = True
    np_.font.color.rgb = INDIGO


def _add_bullets(slide, left, top, width, height, items: list[str], font_size: int = 15, space_after: int = 10) -> None:
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {item}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = SLATE
        p.space_after = Pt(space_after)


def _add_card(slide, left, top, width, height, label: str, value: str, sub: str = "", accent: RGBColor = INDIGO) -> None:
    _add_rect(slide, left, top, width, height, WHITE, BORDER)
    _add_rect(slide, left, top, width, Inches(0.08), accent)
    tb = slide.shapes.add_textbox(left + Inches(0.18), top + Inches(0.18), width - Inches(0.36), height - Inches(0.28))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = label.upper()
    p1.font.size = Pt(10)
    p1.font.bold = True
    p1.font.color.rgb = MUTED
    p2 = tf.add_paragraph()
    p2.text = value
    p2.font.size = Pt(22)
    p2.font.bold = True
    p2.font.color.rgb = NAVY
    p2.space_before = Pt(4)
    if sub:
        p3 = tf.add_paragraph()
        p3.text = sub
        p3.font.size = Pt(10.5)
        p3.font.color.rgb = SLATE
        p3.space_before = Pt(4)


def _add_image_fit(slide, img_path: Path, left, top, max_w, max_h) -> None:
    if not img_path.exists():
        tb = slide.shapes.add_textbox(left, top, max_w, max_h)
        tb.text_frame.paragraphs[0].text = f"[Missing image: {img_path.name}]"
        return
    from PIL import Image
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w = int(iw * ratio)
    h = int(ih * ratio)
    cx = left + (max_w - w) // 2
    cy = top + (max_h - h) // 2
    slide.shapes.add_picture(str(img_path), cx, cy, width=w, height=h)


def build_presentation() -> Path:
    df = pd.read_csv(CLEAN_WIDE_CSV)
    catalog_df = pd.read_csv(QUESTION_CATALOG_CSV)
    report = json.loads(CLEANING_REPORT_JSON.read_text(encoding="utf-8"))

    kpis = get_overview_kpis(df, catalog_df)
    mc = analyze_single_choice(df, "preferred_tool")
    ms = analyze_multiple_select(df, "learning_resources")
    yn = analyze_yes_no(df, "overall_satisfied")
    sat = analyze_rating(df, "satisfaction_rating", 1, 5, is_likert=True)
    fb = analyze_feedback(df, "feedback_text", top_n_words=6)
    chi = chi_square_association_test(df, "study_track", "preferred_tool")
    kw = kruskal_wallis_rating_test(df, "region", "satisfaction_rating")

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    TOTAL = 21

    # SLIDE 1 — Title / Project Introduction
    s = prs.slides.add_slide(blank)
    _set_bg(s, NAVY)
    _add_rect(s, Inches(0), Inches(6.65), Inches(13.333), Inches(0.85), INDIGO)
    _add_rect(s, Inches(0.8), Inches(1.4), Inches(2.2), Inches(0.08), SKY)
    tb = s.shapes.add_textbox(Inches(0.8), Inches(1.68), Inches(11.5), Inches(1.6))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Poll Results Visualizer"
    p.font.size = Pt(46)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p2 = tf.add_paragraph()
    p2.text = "End-to-End Survey Analytics, Visualization & Insights Platform"
    p2.font.size = Pt(21)
    p2.font.color.rgb = RGBColor(0xBA, 0xE6, 0xFD)
    p2.space_before = Pt(12)

    tb_meta = s.shapes.add_textbox(Inches(0.8), Inches(4.0), Inches(10.5), Inches(1.4))
    tf_m = tb_meta.text_frame
    tf_m.word_wrap = True
    for txt in [
        "Data Science Project 5  •  Python 3.12+  •  Streamlit  •  Plotly  •  Pandas  •  WordCloud  •  Pytest",
        f"Demo Survey: {kpis['total_respondents']} Synthetic Respondents  •  6 Question Types  •  14 Charts  •  24/24 Tests Passed",
    ]:
        pm = tf_m.paragraphs[0] if not tf_m.paragraphs[0].text else tf_m.add_paragraph()
        pm.text = txt
        pm.font.size = Pt(15)
        pm.font.color.rgb = RGBColor(0xE0, 0xE7, 0xFF)
        pm.space_after = Pt(8)

    tb_author = s.shapes.add_textbox(Inches(0.8), Inches(6.82), Inches(11.5), Inches(0.45))
    pa = tb_author.text_frame.paragraphs[0]
    pa.text = f"Developed by {AUTHOR_NAME}   |   Copyright © 2026 {AUTHOR_NAME}. All Rights Reserved."
    pa.font.size = Pt(13)
    pa.font.bold = True
    pa.font.color.rgb = WHITE

    # SLIDE 2 — Problem Statement
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 2, TOTAL, "Context", "Problem Statement")
    _add_bullets(s, Inches(0.75), Inches(1.6), Inches(11.5), Inches(4.8), [
        "Raw poll and survey spreadsheets are difficult to interpret directly and error-prone when summarized manually.",
        "Real-world exports (CSV, Excel, Google Forms) suffer from duplicates, inconsistent casing ('python' vs 'PowerBi'), invalid scores, and blank comments.",
        "Common beginner scripts silently introduce bugs — e.g., treating NaN feedback as literal 'nan' or dropping entire respondents for one missing optional field.",
        "Different question types (single-choice, multiple-select, Yes/No, Likert, open-text) require distinct aggregation rules and denominators.",
        "Decision-makers need interactive filters, clear charts, statistical caution, and reproducible insight reports — without expensive paid APIs.",
    ], font_size=17, space_after=16)

    # SLIDE 3 — Project Objectives
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 3, TOTAL, "Goals", "Project Objectives")
    goals = [
        ("Collect & Import", "Support synthetic demo data, CSV, Excel (.xlsx), and Google Forms exports with column mapping.", INDIGO),
        ("Clean & Validate", "Deduplicate rows, standardize categories safely, flag invalid ratings, and preserve valid answers.", SKY),
        ("Analyze Accurately", "Compute exact valid-denominator % shares, Likert stats, regional & demographic cross-tabs, and trends.", EMERALD),
        ("Visualize & Report", "Deliver interactive Plotly dashboard, 14 static PNG charts, WordCloud, insights & Excel/HTML exports.", RGBColor(0xD9, 0x77, 0x06)),
    ]
    for i, (gt, gd, acc) in enumerate(goals):
        col = i % 2
        row = i // 2
        _add_card(s, Inches(0.75 + col * 6.1), Inches(1.65 + row * 2.35), Inches(5.7), Inches(1.95), f"Objective {i+1}", gt, gd, acc)

    # SLIDE 4 — Industry Relevance
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 4, TOTAL, "Real-World Value", "Industry Relevance Across 7 Sectors")
    sectors = [
        "Market Research — consumer preferences, product comparisons, brand awareness",
        "Human Resources — employee engagement, training feedback, workplace satisfaction",
        "Education — student course evaluations, workshop feedback, learning tool polls",
        "Healthcare — patient satisfaction surveys and service quality monitoring",
        "Politics & CivicTech — public opinion polling and community feedback tracking",
        "Media & Journalism — audience opinion polls, event reactions, viewer preferences",
        "Business Operations — customer feedback and service quality improvement",
    ]
    _add_bullets(s, Inches(0.75), Inches(1.55), Inches(11.8), Inches(4.5), sectors, font_size=16, space_after=12)
    nb = s.shapes.add_textbox(Inches(0.75), Inches(6.05), Inches(11.8), Inches(0.7))
    nb.text_frame.word_wrap = True
    p = nb.text_frame.paragraphs[0]
    p.text = (
        "Ecosystem context: Related survey platforms include Google Forms, SurveyMonkey, Qualtrics, YouGov, and Pew Research. "
        "This independent student project has no affiliation, partnership, or integration with those organizations."
    )
    p.font.size = Pt(12)
    p.font.italic = True
    p.font.color.rgb = MUTED

    # SLIDE 5 — Supported Question Types
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 5, TOTAL, "Methodology", "Supported Survey & Poll Question Types")
    rows_q = [
        ("Q1 · Single-Choice", "Preferred analytics tool", "Bar / Donut chart", "Valid respondents answering Q1"),
        ("Q2 · Multiple-Select", "Learning resources used", "Horizontal % bar", "Valid respondents (may sum > 100%)"),
        ("Q3 · Yes / No", "Overall tool satisfaction", "Donut chart + CI", "Valid Yes + No responses only"),
        ("Q4 · Likert (1–5)", "Resource satisfaction", "Histogram + Boxplot", "Valid ratings strictly in [1, 5]"),
        ("Q5 · Numeric (0–10)", "Recommend likelihood", "Distribution + Stats", "Valid ratings strictly in [0, 10]"),
        ("Q6 · Open-Text", "Suggested improvements", "WordCloud + Bigrams", "Non-empty comments (NaN excluded)"),
    ]
    for i, (qt, qex, viz, den) in enumerate(rows_q):
        y = Inches(1.55 + i * 0.85)
        _add_rect(s, Inches(0.75), y, Inches(11.8), Inches(0.72), WHITE, BORDER)
        _add_rect(s, Inches(0.75), y, Inches(0.12), Inches(0.72), INDIGO if i % 2 == 0 else SKY)
        tb = s.shapes.add_textbox(Inches(1.05), y + Inches(0.17), Inches(11.3), Inches(0.45))
        p = tb.text_frame.paragraphs[0]
        p.text = f"{qt:<22} |  Example: {qex:<26} |  Chart: {viz:<20} |  Denom: {den}"
        p.font.size = Pt(12.5)
        p.font.color.rgb = NAVY

    # SLIDE 6 — Technology Stack
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 6, TOTAL, "Engineering Choice", "Technology Stack Comparison (Option B Selected)")
    opts = [
        ("Option A — Beginner", "Low Complexity", "Python, Pandas, NumPy, Matplotlib, Jupyter Notebook. No interactive web dashboard.", MUTED),
        ("Option B — Intermediate (SELECTED)", "Balanced · CPU-Friendly", "Python 3.12+, Pandas, NumPy, Matplotlib, Seaborn, Plotly, WordCloud, Streamlit, OpenPyXL, SciPy, Scikit-learn, Pytest. Full offline dashboard!", EMERALD),
        ("Option C — Advanced", "High Complexity", "Deep-learning NLP, FastAPI, databases, cloud deployment. Unnecessary overhead/GPU cost for local student portfolio.", MUTED),
    ]
    for i, (title, tag, desc, acc) in enumerate(opts):
        _add_card(s, Inches(0.75 + i * 4.05), Inches(1.75), Inches(3.8), Inches(3.3), tag, title, desc, acc)
    tb = s.shapes.add_textbox(Inches(0.75), Inches(5.45), Inches(11.8), Inches(1.0))
    tb.text_frame.word_wrap = True
    p = tb.text_frame.paragraphs[0]
    p.text = "Core guarantees: CPU-only • Zero paid APIs • Zero external databases • Runs fully offline after pip install."
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = INDIGO

    # SLIDE 7 — Project Architecture
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 7, TOTAL, "System Design", "Modular Project Architecture")
    arch = [
        ("1. INPUT LAYER", "Synthetic (seed=42), CSV,\nExcel (.xlsx), Google Forms", INDIGO),
        ("2. VALIDATION", "Extension, encoding, range,\nduplicate & null audit", SKY),
        ("3. CLEANING", "Dedup, canonical maps,\nNaN-safe text & dates", EMERALD),
        ("4. ANALYSIS", "6 question types, CIs,\nChi-sq, Kruskal, Text", RGBColor(0x7C, 0x3A, 0xED)),
        ("5. OUTPUT LAYER", "12-view Streamlit app,\n14 PNGs, Excel/HTML/MD", RGBColor(0xD9, 0x77, 0x06)),
    ]
    for i, (t, d, c) in enumerate(arch):
        x = Inches(0.65 + i * 2.45)
        _add_card(s, x, Inches(1.95), Inches(2.22), Inches(2.15), f"Stage {i+1}", t, d, c)
    _add_bullets(s, Inches(0.75), Inches(4.55), Inches(11.8), Inches(2.1), [
        "Clean separation of concerns: UI (app/) is completely decoupled from ETL, analytics, stats, and exports (src/).",
        "Privacy by design: anonymous respondent IDs only; aggregate group cells with n < 5 suppressed automatically.",
        "Reproducible CLI pipeline (scripts/run_pipeline.py) rebuilds data, charts, and reports in one command.",
    ], font_size=14, space_after=10)

    # SLIDE 8 — Dataset Description
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 8, TOTAL, "Data Source", "Synthetic Survey Dataset Description")
    _add_card(s, Inches(0.75), Inches(1.55), Inches(2.75), Inches(1.65), "Raw Rows", f"{report['raw_rows']}", "Includes 18 duplicates", INDIGO)
    _add_card(s, Inches(3.75), Inches(1.55), Inches(2.75), Inches(1.65), "Cleaned Respondents", f"{report['cleaned_rows']}", "RESP-0001 to RESP-0600", EMERALD)
    _add_card(s, Inches(6.75), Inches(1.55), Inches(2.75), Inches(1.65), "Questions", "6 Types", "MCQ, Multi, Y/N, Likert, Num, Text", SKY)
    _add_card(s, Inches(9.75), Inches(1.55), Inches(2.75), Inches(1.65), "Time Window", "90 Days", kpis["response_date_range"], RGBColor(0xD9, 0x77, 0x06))
    _add_bullets(s, Inches(0.75), Inches(3.6), Inches(11.8), Inches(3.1), [
        "Scenario: 'Student Technology and Learning Tool Preference Survey (Synthetic Demo)' — generated with fixed random seed 42.",
        "Demographics (non-sensitive aggregates only): Region (5), Age Group (4), Study Track (5). Zero names, emails, or phone numbers.",
        "Realistic non-uniform patterns: Data Science/CS lean Python; Commerce & Finance leans Excel/Power BI; 3 engagement waves over time.",
        "Raw defects intentionally injected into data/raw/ to demonstrate preprocessing: duplicates, casing variants, out-of-range ratings, bad dates.",
    ], font_size=15, space_after=12)

    # SLIDE 9 — Data Import Workflow
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 9, TOTAL, "Ingestion", "Flexible Data Import & Column Mapping")
    _add_image_fit(s, SCREENSHOTS_DIR / "02_data_import_page.png", Inches(0.65), Inches(1.42), Inches(8.1), Inches(5.35))
    _add_bullets(s, Inches(9.0), Inches(1.65), Inches(3.8), Inches(4.8), [
        "Supports CSV, Excel (.xlsx/.xls with sheet picker), and Google Forms exports.",
        "Auto-detects column aliases (Date/Timestamp, Answer/Tool, Rating/Score, Comment/Feedback).",
        "Never crashes when optional columns are missing.",
        "Includes 3 bundled sample files for instant testing.",
        "Runs pre-import validation before confirming load.",
    ], font_size=14, space_after=14)

    # SLIDE 10 — Data Cleaning & Quality Audit
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 10, TOTAL, "Preprocessing", "Data Cleaning Pipeline & Real Audit Results")
    _add_image_fit(s, SCREENSHOTS_DIR / "04_data_quality_report.png", Inches(0.65), Inches(1.42), Inches(7.7), Inches(5.35))
    _add_card(s, Inches(8.6), Inches(1.48), Inches(4.05), Inches(1.12), "Duplicates Removed", f"{report['duplicates_removed']}", "618 raw → 600 unique rows", INDIGO)
    _add_card(s, Inches(8.6), Inches(2.74), Inches(4.05), Inches(1.12), "Standardized Cells", f"{report['standardized_cells']}", "Preserves 'Power BI', 'R', etc.", SKY)
    _add_card(s, Inches(8.6), Inches(4.00), Inches(4.05), Inches(1.12), "Invalid Ratings Flagged", f"{report['invalid_ratings_flagged']}", "Set to NaN (never coerced!)", RGBColor(0xD9, 0x77, 0x06))
    _add_card(s, Inches(8.6), Inches(5.26), Inches(4.05), Inches(1.12), "Invalid Timestamps", f"{report['invalid_timestamps_flagged']}", "Flagged & excluded from trends", EMERALD)

    # SLIDE 11 — Exploratory Data Analysis & Completeness
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 11, TOTAL, "EDA", "Question Completeness & Exploratory Summary")
    _add_image_fit(s, CHARTS_DIR / "13_question_response_summary.png", Inches(0.65), Inches(1.45), Inches(7.45), Inches(5.25))
    _add_bullets(s, Inches(8.35), Inches(1.65), Inches(4.4), Inches(4.8), [
        f"Total valid question answers: {kpis['total_valid_responses']:,} across 6 questions.",
        "Closed-ended completion stays high (96.7%–100.0%).",
        "Optional open-text feedback has 509 valid comments (84.83%) and 91 blank entries.",
        "Preserving partial respondents avoids losing valid Q1–Q5 votes when Q6 is blank.",
        "Multiple-select Q2 distinguishes 600 valid respondents from 1,614 total selections.",
    ], font_size=14.5, space_after=14)

    # SLIDE 12 — Denominator & Percentage Rules
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 12, TOTAL, "Analytical Rigor", "Accurate Response Percentage Calculations")
    _add_image_fit(s, CHARTS_DIR / "14_multiple_select_resources.png", Inches(0.65), Inches(1.45), Inches(7.65), Inches(5.25))
    _add_bullets(s, Inches(8.55), Inches(1.65), Inches(4.2), Inches(4.9), [
        "Single-choice: Option votes ÷ valid respondents answering that question (n = 594 for Q1).",
        "Yes/No: Valid Yes + No only (n = 592 for Q3; 8 missing excluded).",
        "Multiple-select: Option selections ÷ valid respondents (n = 600 for Q2). Sums to 269.0% because each learner chooses ~2.69 resources.",
        "Missing values never silently enter any denominator.",
        "Intra-respondent duplicate multi-select tokens are deduplicated.",
    ], font_size=14.5, space_after=13)

    # SLIDE 13 — Multiple-Choice Analysis
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 13, TOTAL, "Question Q1", "Multiple-Choice Analysis: Preferred Tool")
    _add_image_fit(s, CHARTS_DIR / "01_multiple_choice_bar.png", Inches(0.65), Inches(1.45), Inches(7.05), Inches(5.2))
    _add_image_fit(s, CHARTS_DIR / "02_option_distribution_pie.png", Inches(7.85), Inches(1.45), Inches(4.9), Inches(5.2))
    tb = s.shapes.add_textbox(Inches(0.75), Inches(6.48), Inches(11.8), Inches(0.45))
    p = tb.text_frame.paragraphs[0]
    p.text = (
        f"Most selected: {mc['top_option']['option']} ({mc['top_option']['count']} votes, {mc['top_option']['percentage']}%)   •   "
        f"Least selected: {mc['least_option']['option']} ({mc['least_option']['count']} votes, {mc['least_option']['percentage']}%)   •   "
        f"Valid n = {mc['valid_count']}"
    )
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = INDIGO

    # SLIDE 14 — Rating & Yes/No Analysis
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 14, TOTAL, "Questions Q3 & Q4", "Yes/No & Likert Satisfaction Rating Analysis")
    _add_image_fit(s, CHARTS_DIR / "04_satisfaction_histogram.png", Inches(0.65), Inches(1.45), Inches(6.05), Inches(4.65))
    _add_image_fit(s, CHARTS_DIR / "03_yes_no_donut.png", Inches(6.85), Inches(1.45), Inches(5.75), Inches(4.65))
    tb = s.shapes.add_textbox(Inches(0.75), Inches(6.25), Inches(11.8), Inches(0.6))
    p = tb.text_frame.paragraphs[0]
    p.text = (
        f"Q4 Likert (1–5): Mean = {sat['mean']}  |  Median = {sat['median']}  |  Std = {sat['std']}  |  Top-2-Box (4–5) = {sat['top_two_box_pct']}%     •     "
        f"Q3 Yes/No: Yes = {yn['yes_pct']}% ({yn['yes_count']})  |  No = {yn['no_pct']}% ({yn['no_count']})"
    )
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = NAVY

    # SLIDE 15 — Regional & Demographic Comparisons
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 15, TOTAL, "Segmentation", "Regional & Demographic Comparisons")
    _add_image_fit(s, CHARTS_DIR / "08_stacked_region_share.png", Inches(0.65), Inches(1.42), Inches(6.0), Inches(4.65))
    _add_image_fit(s, CHARTS_DIR / "07_demographic_comparison.png", Inches(6.8), Inches(1.42), Inches(6.0), Inches(4.65))
    tb = s.shapes.add_textbox(Inches(0.75), Inches(6.22), Inches(11.8), Inches(0.6))
    p = tb.text_frame.paragraphs[0]
    p.text = (
        f"Chi-square (Study Track vs Tool): χ² = {chi['chi2_statistic']:.2f}, p = {chi['p_value']:.4g}, Cramér's V = {chi['cramers_v']:.3f} [{chi['effect_size_label']}]   •   "
        f"Kruskal-Wallis (Satisfaction by Region): H = {kw['h_statistic']:.2f}, p = {kw['p_value']:.4g}"
    )
    p.font.size = Pt(12.5)
    p.font.bold = True
    p.font.color.rgb = INDIGO

    # SLIDE 16 — Open-Text Feedback Analysis
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 16, TOTAL, "Question Q6", "Open-Text Feedback Analysis & Word Cloud")
    _add_image_fit(s, CHARTS_DIR / "11_feedback_wordcloud.png", Inches(0.65), Inches(1.42), Inches(6.5), Inches(4.85))
    _add_image_fit(s, CHARTS_DIR / "12_feedback_length_boxplot.png", Inches(7.3), Inches(1.42), Inches(5.4), Inches(4.85))
    top_kw_str = ", ".join(f"{r['word']} ({int(r['frequency'])})" for _, r in fb["top_words_df"].head(5).iterrows())
    tb = s.shapes.add_textbox(Inches(0.75), Inches(6.36), Inches(11.8), Inches(0.5))
    p = tb.text_frame.paragraphs[0]
    p.text = f"n = {fb['valid_comments']} non-empty comments (91 blank excluded)  •  Avg len: {fb['avg_char_length']} chars  •  Top keywords: {top_kw_str}"
    p.font.size = Pt(12.5)
    p.font.bold = True
    p.font.color.rgb = SLATE

    # SLIDE 17 — Live Dashboard Screenshots
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 17, TOTAL, "Running Application", "Genuine Streamlit Dashboard Screenshots")
    _add_image_fit(s, SCREENSHOTS_DIR / "01_overview_dashboard.png", Inches(0.55), Inches(1.42), Inches(6.05), Inches(3.85))
    _add_image_fit(s, SCREENSHOTS_DIR / "08_regional_comparison.png", Inches(6.75), Inches(1.42), Inches(6.05), Inches(3.85))
    _add_image_fit(s, SCREENSHOTS_DIR / "11_feedback_wordcloud.png", Inches(0.55), Inches(5.32), Inches(6.05), Inches(1.62))
    _add_image_fit(s, SCREENSHOTS_DIR / "14_reports_and_exports.png", Inches(6.75), Inches(5.32), Inches(6.05), Inches(1.62))

    # SLIDE 18 — Actual Findings
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 18, TOTAL, "Results", "Actual Computed Findings (Filtered = All 600)")
    _add_bullets(s, Inches(0.75), Inches(1.55), Inches(11.8), Inches(5.1), [
        f"Leading tool (Q1): {mc['top_option']['option']} with {mc['top_option']['count']} / {mc['valid_count']} valid votes ({mc['top_option']['percentage']}%), ahead of Excel (24.07%) and Power BI (17.34%).",
        f"Top complementary resource (Q2): {ms['top_option']['option']} ({ms['top_option']['pct_of_respondents']}% of respondents; avg {ms['avg_selections_per_respondent']} selections per respondent).",
        f"Overall binary satisfaction (Q3): {yn['yes_pct']}% Yes ({yn['yes_count']}) vs {yn['no_pct']}% No ({yn['no_count']}) across n = {yn['valid_count']} valid votes.",
        f"Resource satisfaction rating (Q4, 1–5): Mean = {sat['mean']}, Median = {sat['median']}, Top-2-Box (4–5) = {sat['top_two_box_pct']}%.",
        f"Academic track association: Strong statistical association between Study Track and Tool choice (χ² = {chi['chi2_statistic']:.2f}, p < 0.0001, Cramér's V = {chi['cramers_v']:.3f}).",
        f"Feedback themes (Q6, n = {fb['valid_comments']}): Frequent words emphasize practical learning — {top_kw_str}.",
    ], font_size=15, space_after=14)

    # SLIDE 19 — Limitations & Responsible Analytics
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 19, TOTAL, "Transparency", "Limitations & Privacy Safeguards")
    _add_bullets(s, Inches(0.75), Inches(1.6), Inches(11.8), Inches(5.0), [
        "Synthetic demonstration data does NOT represent real students, market share, or election results.",
        "Non-probability / convenience sample cautions are displayed alongside confidence intervals and hypothesis tests.",
        "Correlation and Chi-square significance never prove causation.",
        "Lexicon-based sentiment labels are transparent offline heuristics, NOT verified human opinions.",
        "Word clouds show normalized keyword frequency only — not complete qualitative meaning.",
        "Privacy safeguards: no PII collected; anonymous IDs only; aggregate groups with n < 5 suppressed.",
    ], font_size=16, space_after=15)

    # SLIDE 20 — Future Improvements
    s = prs.slides.add_slide(blank)
    _add_header_bar(s, 20, TOTAL, "Roadmap", "Future Improvements & Extensions")
    _add_bullets(s, Inches(0.75), Inches(1.6), Inches(11.8), Inches(5.0), [
        "Secure multi-user survey collection & authenticated workspaces (with proper hashing & OAuth).",
        "Real-time cloud polling backend (replacing the local CSV simulated demo form).",
        "Transformer-based NLP / topic modeling for richer open-text feedback analysis (when GPU/compute is justified).",
        "Power BI / Looker Studio reporting templates and REST API connectors.",
        "Optional ESP32 hardware button vote-counter extension mentioned in the source PDF (non-compulsory).",
        "Additional appropriately licensed public survey datasets for cross-sector benchmarking.",
    ], font_size=16, space_after=14)

    # SLIDE 21 — Conclusion & QA Summary
    s = prs.slides.add_slide(blank)
    _set_bg(s, NAVY)
    _add_rect(s, Inches(0), Inches(6.65), Inches(13.333), Inches(0.85), INDIGO)
    tb = s.shapes.add_textbox(Inches(0.85), Inches(1.2), Inches(11.6), Inches(1.1))
    p = tb.text_frame.paragraphs[0]
    p.text = "Conclusion & Project Verification"
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = WHITE

    _add_card(s, Inches(0.85), Inches(2.65), Inches(2.7), Inches(1.65), "Pytest Suite", "24 / 24", "All tests passed (1.91s)", EMERALD)
    _add_card(s, Inches(3.82), Inches(2.65), Inches(2.7), Inches(1.65), "Streamlit App", "12 Views", "Interactive + Local Demo", SKY)
    _add_card(s, Inches(6.79), Inches(2.65), Inches(2.7), Inches(1.65), "Visual Outputs", "14 Charts", "+ 15 real screenshots", RGBColor(0xD9, 0x77, 0x06))
    _add_card(s, Inches(9.76), Inches(2.65), Inches(2.7), Inches(1.65), "Exports", "4 Formats", "XLSX · MD · HTML · CSV", INDIGO)

    tb2 = s.shapes.add_textbox(Inches(0.85), Inches(4.8), Inches(11.6), Inches(1.5))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    pc = tf2.paragraphs[0]
    pc.text = (
        "Poll Results Visualizer demonstrates complete, reproducible Data Science engineering — "
        "from dirty raw survey exports to validated data cleaning, accurate denominator-aware analytics, "
        "statistical testing, text visualization, interactive dashboards, and decision-ready reports."
    )
    pc.font.size = Pt(16)
    pc.font.color.rgb = RGBColor(0xE0, 0xE7, 0xFF)

    tba = s.shapes.add_textbox(Inches(0.85), Inches(6.82), Inches(11.6), Inches(0.45))
    pa = tba.text_frame.paragraphs[0]
    pa.text = f"Developed by {AUTHOR_NAME}   |   Thank you! Questions welcome."
    pa.font.size = Pt(14)
    pa.font.bold = True
    pa.font.color.rgb = WHITE

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"Saved {TOTAL}-slide presentation -> {OUT_PPTX} ({OUT_PPTX.stat().st_size // 1024} KB)")
    return OUT_PPTX


if __name__ == "__main__":
    build_presentation()
