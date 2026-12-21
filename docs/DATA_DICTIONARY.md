# Data Dictionary — Poll Results Visualizer

**Dataset:** *Student Technology and Learning Tool Preference Survey (Synthetic Demo)*  
**Notice:** 100% synthetic data generated with fixed seed `42`. Zero real names, emails, phone numbers, or sensitive PII.

## Wide-Format Table (`poll_responses_clean_wide.csv`)

| Column | Type | Question / Role | Allowed Values / Range | Nullable |
| --- | --- | --- | --- | --- |
| `poll_id` | string | Survey identifier | `POLL-2026-TECH-001` | No |
| `respondent_id` | string | Anonymous respondent key | `RESP-0001` to `RESP-0600` | No |
| `timestamp` | datetime | Submission timestamp | `2026-09-15` to `2026-12-14` | Yes (invalid dates set NaT) |
| `age_group` | categorical | Non-sensitive age bracket | `18–20`, `21–24`, `25–34`, `35+` | Yes |
| `region` | categorical | Geographic zone | `North`, `South`, `East`, `West`, `Central` | Yes |
| `study_track` | categorical | Academic / study group | `Data Science`, `Business Analytics`, `Computer Science`, `Commerce & Finance`, `Other` | Yes |
| `preferred_tool` | categorical | **Q1** (`single_choice`): Preferred primary tool | `Python`, `Excel`, `Power BI`, `Tableau`, `R` | Yes |
| `learning_resources` | string (`|`-sep) | **Q2** (`multiple_select`): Additional resources | `YouTube Tutorials`, `Interactive Notebooks`, `Official Documentation`, `Online Courses`, `Study Groups`, `Practice Projects` | Yes |
| `overall_satisfied` | categorical | **Q3** (`yes_no`): Satisfied with selected tool? | `Yes`, `No` | Yes |
| `satisfaction_rating` | float | **Q4** (`likert`): Resource satisfaction | `1` (Very dissatisfied) to `5` (Very satisfied) | Yes |
| `recommendation_score` | float | **Q5** (`numeric_rating`): Recommend likelihood | `0` to `10` | Yes |
| `feedback_text` | string | **Q6** (`open_text`): Suggested improvement | Free text (trimmed; blank stored as `NaN`) | Yes |
| `date` | date | Derived from `timestamp` | `YYYY-MM-DD` | Yes |
| `week` | string | Derived ISO weekly period | Pandas week period label | Yes |
| `month` | string | Derived monthly period | `YYYY-MM` | Yes |
| `day_of_week` | string | Derived weekday name | `Monday`–`Sunday` | Yes |
| `feedback_length` | int | Character length of cleaned feedback | `>= 0` (`0` when blank; never `len("nan")`) | No |
| `feedback_word_count` | int | Word count of cleaned feedback | `>= 0` (`0` when blank) | No |

## Question Catalog (`question_catalog.csv`)
Stores `poll_id`, `question_id`, `question_column`, `question_text`, `question_type`, `allowed_options`, `scale_min`, `scale_max`, and `required` so the app analyzes multiple questions dynamically rather than hard-coding one column.

## Normalized Long-Format Table (`poll_responses_clean_long.csv`)
Transforms every respondent-question pair into one row (`response_id`, `poll_id`, `respondent_id`, `timestamp`, demographics, `question_id`, `question_text`, `question_type`, `selected_option`, `numeric_rating`, `feedback_text`).
