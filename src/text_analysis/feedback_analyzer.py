"""Open-text feedback processing, keyword frequency, n-grams, word cloud, and heuristic sentiment.

Design safeguards:
  - Missing/blank comments are explicitly excluded (never converted into literal "nan").
  - Word clouds are documented as keyword-frequency visualizations, not complete opinion summaries.
  - Sentiment uses a transparent rule-based lexicon (offline, zero external APIs) and is
    explicitly labeled as heuristic/model-derived rather than verified human sentiment.
  - Gracefully continues if optional `wordcloud` package is unavailable.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from src.config import NEGATION_WORDS, NEGATIVE_WORDS, POSITIVE_WORDS, STOPWORDS

try:
    from wordcloud import WordCloud
    WORDCLOUD_AVAILABLE = True
except ImportError:
    WORDCLOUD_AVAILABLE = False


def normalize_text_tokens(text: str, extra_stopwords: Optional[set] = None) -> List[str]:
    """Normalize text to lowercase alpha tokens excluding stopwords and very short words."""
    if not text or not isinstance(text, str):
        return []
    sw = STOPWORDS | (extra_stopwords or set())
    cleaned = re.sub(r"[^a-zA-Z0-9\s'-]", " ", text.lower())
    tokens = []
    for raw in cleaned.split():
        tok = raw.strip("'-")
        if len(tok) < 3:
            continue
        if tok.isdigit():
            continue
        if tok in sw:
            continue
        tokens.append(tok)
    return tokens


def extract_non_empty_comments(df: pd.DataFrame, text_col: str = "feedback_text") -> pd.Series:
    """Return Series of non-missing, non-empty stripped comments."""
    if df is None or df.empty or text_col not in df.columns:
        return pd.Series(dtype=str)
    s = df[text_col].dropna().astype(str).str.strip()
    s = s[(s != "") & (~s.str.lower().isin(["nan", "none", "null", "n/a", "na"]))]
    return s


def compute_word_frequencies(comments: pd.Series, top_n: int = 25) -> pd.DataFrame:
    """Return top-N normalized keyword frequencies."""
    counter: Counter = Counter()
    for text in comments:
        counter.update(normalize_text_tokens(str(text)))
    if not counter:
        return pd.DataFrame(columns=["word", "frequency", "pct_of_tokens"])
    total_tokens = sum(counter.values())
    top = counter.most_common(top_n)
    return pd.DataFrame(
        [
            {"word": w, "frequency": int(c), "pct_of_tokens": round(100.0 * c / total_tokens, 2)}
            for w, c in top
        ]
    )


def compute_bigram_frequencies(comments: pd.Series, top_n: int = 15) -> pd.DataFrame:
    """Return top-N two-word phrases (bigrams) from normalized tokens."""
    counter: Counter = Counter()
    for text in comments:
        tokens = normalize_text_tokens(str(text))
        for i in range(len(tokens) - 1):
            counter[(tokens[i], tokens[i + 1])] += 1
    if not counter:
        return pd.DataFrame(columns=["phrase", "frequency"])
    return pd.DataFrame(
        [{"phrase": f"{a} {b}", "frequency": int(c)} for (a, b), c in counter.most_common(top_n)]
    )


def classify_sentiment_lexicon(text: str) -> Dict[str, Any]:
    """Transparent offline lexicon sentiment classifier with simple negation window.

    Returns label in {'Positive', 'Neutral', 'Negative'} and raw matched-word score.
    NOTE: Does NOT fabricate calibrated probability/confidence scores.
    """
    if not text or not isinstance(text, str) or not text.strip():
        return {"sentiment_label": "No Comment", "lexicon_score": 0, "matched_pos": 0, "matched_neg": 0}

    cleaned = re.sub(r"[^a-zA-Z0-9\s']", " ", text.lower())
    words = cleaned.split()
    pos_hits = 0
    neg_hits = 0

    for i, w in enumerate(words):
        negated = any(words[j] in NEGATION_WORDS for j in range(max(0, i - 2), i))
        if w in POSITIVE_WORDS:
            if negated:
                neg_hits += 1
            else:
                pos_hits += 1
        elif w in NEGATIVE_WORDS:
            if negated:
                pos_hits += 1
            else:
                neg_hits += 1

    score = pos_hits - neg_hits
    if score > 0:
        label = "Positive"
    elif score < 0:
        label = "Negative"
    else:
        label = "Neutral"

    return {
        "sentiment_label": label,
        "lexicon_score": int(score),
        "matched_pos": int(pos_hits),
        "matched_neg": int(neg_hits),
    }


def analyze_feedback(
    df: pd.DataFrame,
    text_col: str = "feedback_text",
    top_n_words: int = 25,
    top_n_bigrams: int = 15,
) -> Dict[str, Any]:
    """Run complete open-text feedback analysis on filtered DataFrame."""
    total_rows = int(len(df)) if df is not None else 0
    comments = extract_non_empty_comments(df, text_col)
    valid_count = int(len(comments))
    empty_count = total_rows - valid_count

    if valid_count == 0:
        return {
            "total_rows": total_rows,
            "valid_comments": 0,
            "empty_comments": empty_count,
            "comment_rate_pct": 0.0,
            "avg_char_length": 0.0,
            "median_char_length": 0.0,
            "avg_word_count": 0.0,
            "total_filtered_tokens": 0,
            "unique_filtered_tokens": 0,
            "top_words_df": pd.DataFrame(columns=["word", "frequency", "pct_of_tokens"]),
            "top_bigrams_df": pd.DataFrame(columns=["phrase", "frequency"]),
            "sentiment_summary_df": pd.DataFrame(columns=["sentiment_label", "count", "percentage"]),
            "annotated_df": pd.DataFrame(),
            "wordcloud_available": WORDCLOUD_AVAILABLE,
            "method_note": "No non-empty comments available for text analysis.",
        }

    lengths = comments.str.len()
    word_counts = comments.str.split().str.len()

    all_tokens: List[str] = []
    for text in comments:
        all_tokens.extend(normalize_text_tokens(str(text)))

    top_words_df = compute_word_frequencies(comments, top_n=top_n_words)
    top_bigrams_df = compute_bigram_frequencies(comments, top_n=top_n_bigrams)

    # Build annotated anonymous feedback table
    ann_rows = []
    for idx, comment in comments.items():
        s_res = classify_sentiment_lexicon(comment)
        row_info = {
            "respondent_id": str(df.at[idx, "respondent_id"]) if "respondent_id" in df.columns else f"RESP-{idx}",
            "preferred_tool": str(df.at[idx, "preferred_tool"]) if "preferred_tool" in df.columns and pd.notna(df.at[idx, "preferred_tool"]) else "N/A",
            "region": str(df.at[idx, "region"]) if "region" in df.columns and pd.notna(df.at[idx, "region"]) else "N/A",
            "satisfaction_rating": df.at[idx, "satisfaction_rating"] if "satisfaction_rating" in df.columns else np.nan,
            "feedback_text": comment,
            "char_length": int(len(comment)),
            "word_count": int(len(comment.split())),
            "lexicon_sentiment": s_res["sentiment_label"],
            "lexicon_score": s_res["lexicon_score"],
        }
        ann_rows.append(row_info)

    annotated_df = pd.DataFrame(ann_rows)
    sent_counts = annotated_df["lexicon_sentiment"].value_counts()
    sent_order = ["Positive", "Neutral", "Negative"]
    sent_rows = []
    for lbl in sent_order:
        c = int(sent_counts.get(lbl, 0))
        sent_rows.append(
            {
                "sentiment_label": lbl,
                "count": c,
                "percentage": round(100.0 * c / valid_count, 2),
            }
        )
    sentiment_summary_df = pd.DataFrame(sent_rows)

    return {
        "total_rows": total_rows,
        "valid_comments": valid_count,
        "empty_comments": empty_count,
        "comment_rate_pct": round(100.0 * valid_count / total_rows, 2) if total_rows > 0 else 0.0,
        "avg_char_length": round(float(lengths.mean()), 1),
        "median_char_length": round(float(lengths.median()), 1),
        "avg_word_count": round(float(word_counts.mean()), 1),
        "total_filtered_tokens": int(len(all_tokens)),
        "unique_filtered_tokens": int(len(set(all_tokens))),
        "top_words_df": top_words_df,
        "top_bigrams_df": top_bigrams_df,
        "sentiment_summary_df": sentiment_summary_df,
        "annotated_df": annotated_df,
        "wordcloud_available": WORDCLOUD_AVAILABLE,
        "method_note": (
            "Sentiment labels are heuristic, lexicon-based estimates (offline word matching with a "
            "2-word negation window). They are NOT verified human opinions and no calibrated confidence "
            "score is claimed. Word clouds show keyword frequency only."
        ),
    }


def generate_wordcloud_object(
    comments: pd.Series,
    width: int = 1000,
    height: int = 500,
    background_color: str = "white",
    colormap: str = "viridis",
    max_words: int = 100,
) -> Optional[Any]:
    """Generate a WordCloud object from filtered non-empty comments."""
    if not WORDCLOUD_AVAILABLE or comments is None or comments.empty:
        return None
    freq_counter: Counter = Counter()
    for text in comments:
        freq_counter.update(normalize_text_tokens(str(text)))
    if not freq_counter:
        return None

    wc = WordCloud(
        width=width,
        height=height,
        background_color=background_color,
        colormap=colormap,
        max_words=max_words,
        random_state=42,
        prefer_horizontal=0.85,
        collocations=False,
    ).generate_from_frequencies(dict(freq_counter))
    return wc


def save_wordcloud_image(comments: pd.Series, output_path: Path) -> Tuple[bool, str]:
    """Generate and save a WordCloud PNG to disk. Returns (success, message)."""
    if not WORDCLOUD_AVAILABLE:
        return False, "wordcloud package is not installed; skipped image generation."
    wc = generate_wordcloud_object(comments)
    if wc is None:
        return False, "No valid feedback keywords available for word cloud."
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wc.to_file(str(output_path))
    return True, f"Saved word cloud to {output_path}"
