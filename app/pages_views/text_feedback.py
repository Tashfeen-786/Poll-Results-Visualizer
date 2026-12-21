"""Page 9 — Open-Text Feedback Analysis (Word Cloud, Keywords, Bigrams, Lengths, Lexicon Sentiment)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from app.components.ui_components import (
    render_hero,
    render_kpi_card,
    render_note,
    render_section_title,
    render_warning_box,
)
from src.text_analysis.feedback_analyzer import (
    WORDCLOUD_AVAILABLE,
    analyze_feedback,
    extract_non_empty_comments,
    generate_wordcloud_object,
)
from src.visualization.plotly_charts import (
    plot_rating_boxplot,
    plot_sentiment_bar,
    plot_top_words_bar,
)


def render_text_feedback(df: pd.DataFrame) -> None:
    render_hero(
        badge="OPEN-TEXT & FEEDBACK ANALYSIS",
        title="Open-Text Feedback Analysis",
        subtitle="Explore keyword frequencies, word clouds, repeated phrases, comment lengths, and transparent offline lexicon sentiment across anonymized feedback.",
    )

    if df.empty or "feedback_text" not in df.columns:
        st.warning("No open-text feedback column available in the current dataset.")
        return

    res = analyze_feedback(df, "feedback_text", top_n_words=20, top_n_bigrams=12)

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        render_kpi_card("Valid Comments", f"{res['valid_comments']:,}", f"{res['comment_rate_pct']}% of filtered rows", "primary")
    with k2:
        render_kpi_card("Blank Excluded", f"{res['empty_comments']:,}", "Never turned into 'nan'", "amber")
    with k3:
        render_kpi_card("Avg Length", f"{res['avg_char_length']} chars", f"Median: {res['median_char_length']}", "sky")
    with k4:
        render_kpi_card("Avg Words", f"{res['avg_word_count']}", "Per non-empty comment", "accent")
    with k5:
        render_kpi_card("Unique Keywords", f"{res['unique_filtered_tokens']:,}", f"{res['total_filtered_tokens']:,} total tokens", "violet")

    if res["valid_comments"] == 0:
        st.info("No non-empty comments match the active filter selection.")
        return

    render_warning_box(res["method_note"])

    # Word Cloud + Top Words
    wc_col, kw_col = st.columns([1.15, 1.0])
    with wc_col:
        render_section_title("Feedback Keyword Word Cloud")
        if WORDCLOUD_AVAILABLE:
            comments = extract_non_empty_comments(df, "feedback_text")
            wc = generate_wordcloud_object(comments, width=960, height=480, colormap="viridis")
            if wc is not None:
                fig, ax = plt.subplots(figsize=(9.5, 4.7))
                ax.imshow(wc, interpolation="bilinear")
                ax.axis("off")
                fig.tight_layout(pad=0.2)
                st.pyplot(fig)
                plt.close(fig)
                st.caption("A word cloud visualizes normalized keyword frequency only; always read comments in context.")
            else:
                st.info("Not enough valid tokens to render word cloud.")
        else:
            st.info("Optional `wordcloud` package not installed — showing keyword frequency chart instead.")

    with kw_col:
        render_section_title("Top Filtered Keywords")
        st.plotly_chart(plot_top_words_bar(res["top_words_df"], "Most Frequent Feedback Words", "word"), use_container_width=True)

    # Bigrams + Sentiment
    c_bi, c_sent = st.columns([1.0, 1.0])
    with c_bi:
        render_section_title("Repeated Two-Word Phrases (Bigrams)")
        st.plotly_chart(plot_top_words_bar(res["top_bigrams_df"], "Top Bigrams in Feedback", "phrase"), use_container_width=True)
    with c_sent:
        render_section_title("Heuristic Lexicon Sentiment (Model-Derived)")
        st.plotly_chart(plot_sentiment_bar(res["sentiment_summary_df"]), use_container_width=True)

    # Feedback length vs satisfaction
    if "satisfaction_rating" in df.columns and "feedback_length" in df.columns:
        render_section_title("Feedback Length by Satisfaction Rating")
        non_empty_len_df = df[df["feedback_length"] > 0].copy()
        if not non_empty_len_df.empty:
            st.plotly_chart(
                plot_rating_boxplot(non_empty_len_df, "satisfaction_rating", "feedback_length", "Comment Character Length Across Ratings (Non-Empty Only)"),
                use_container_width=True,
            )

    # Inspect Anonymized Comments
    render_section_title("Inspect Anonymized Open-Text Comments")
    ann_df = res["annotated_df"]
    f1, f2 = st.columns([1, 2])
    with f1:
        sent_pick = st.multiselect("Filter by heuristic sentiment", ["Positive", "Neutral", "Negative"], default=["Positive", "Neutral", "Negative"])
    with f2:
        kw_filter = st.text_input("Filter comments containing keyword", "")

    view = ann_df[ann_df["lexicon_sentiment"].isin(sent_pick)].copy()
    if kw_filter.strip():
        view = view[view["feedback_text"].str.contains(kw_filter.strip(), case=False, na=False)]

    render_note(f"Showing {len(view)} of {len(ann_df)} anonymized comments (respondent IDs only; no personal identifiers).")
    st.dataframe(
        view[["respondent_id", "preferred_tool", "region", "satisfaction_rating", "lexicon_sentiment", "word_count", "feedback_text"]],
        use_container_width=True,
        hide_index=True,
        height=340,
    )
