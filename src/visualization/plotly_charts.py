"""Interactive Plotly chart builders for the Streamlit Poll Results Visualizer."""

from __future__ import annotations

from typing import Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.config import (
    CATEGORICAL_COLORS,
    LIKERT_COLORS,
    PALETTE_ACCENT,
    PALETTE_DANGER,
    PALETTE_PRIMARY,
    PALETTE_SECONDARY,
    PALETTE_WARNING,
    TOOL_COLORS,
    YES_NO_COLORS,
)


def _apply_clean_layout(fig: go.Figure, title: str, height: int = 400, xaxis_title: str = "", yaxis_title: str = "") -> go.Figure:
    """Apply consistent clean analytics styling across all Plotly figures."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color="#0F172A", family="Inter, Segoe UI, sans-serif"), x=0.01),
        height=height,
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,1)",
        margin=dict(l=45, r=25, t=65, b=78),
        font=dict(size=12, color="#334155", family="Inter, Segoe UI, sans-serif"),
        legend=dict(orientation="h", yanchor="top", y=-0.22, xanchor="center", x=0.5),
        hoverlabel=dict(bgcolor="#0F172A", font_color="white", font_size=12),
    )
    if xaxis_title:
        fig.update_xaxes(title_text=xaxis_title, showgrid=False, linecolor="#CBD5E1")
    if yaxis_title:
        fig.update_yaxes(title_text=yaxis_title, gridcolor="#E2E8F0", linecolor="#CBD5E1")
    return fig


def plot_single_choice_bar(summary_df: pd.DataFrame, title: str = "Option Vote Counts & Share") -> go.Figure:
    """Interactive vertical bar chart with count and percentage labels."""
    if summary_df is None or summary_df.empty:
        return _empty_fig(title, "No valid responses for this question.")

    colors = [TOOL_COLORS.get(opt, CATEGORICAL_COLORS[i % len(CATEGORICAL_COLORS)]) for i, opt in enumerate(summary_df["option"])]
    text_labels = [f"{int(c)} ({p:.1f}%)" for c, p in zip(summary_df["count"], summary_df["percentage"])]

    fig = go.Figure(
        data=[
            go.Bar(
                x=summary_df["option"],
                y=summary_df["count"],
                text=text_labels,
                textposition="outside",
                marker=dict(color=colors, line=dict(color="rgba(15,23,42,0.08)", width=1)),
                hovertemplate="<b>%{x}</b><br>Votes: %{y}<br>Share: %{customdata:.2f}%<extra></extra>",
                customdata=summary_df["percentage"],
            )
        ]
    )
    ymax = max(float(summary_df["count"].max()) * 1.18, 5)
    fig.update_yaxes(range=[0, ymax])
    return _apply_clean_layout(fig, title, height=400, xaxis_title="Option", yaxis_title="Number of Votes")


def plot_single_choice_pie(summary_df: pd.DataFrame, title: str = "Option Percentage Share") -> go.Figure:
    """Clean pie/donut chart for low-cardinality single-choice questions (<= 7 options)."""
    if summary_df is None or summary_df.empty:
        return _empty_fig(title, "No valid responses available.")
    colors = [TOOL_COLORS.get(opt, CATEGORICAL_COLORS[i % len(CATEGORICAL_COLORS)]) for i, opt in enumerate(summary_df["option"])]
    fig = go.Figure(
        data=[
            go.Pie(
                labels=summary_df["option"],
                values=summary_df["count"],
                hole=0.38,
                marker=dict(colors=colors, line=dict(color="#FFFFFF", width=2)),
                textinfo="label+percent",
                hovertemplate="<b>%{label}</b><br>Votes: %{value}<br>Share: %{percent}<extra></extra>",
            )
        ]
    )
    return _apply_clean_layout(fig, title, height=400)


def plot_multiple_select_bar(summary_df: pd.DataFrame, title: str = "Multiple-Select Adoption (% of Respondents)") -> go.Figure:
    """Horizontal bar chart explicitly showing % of valid respondents (may exceed 100% total)."""
    if summary_df is None or summary_df.empty:
        return _empty_fig(title, "No multiple-select responses available.")
    df_plot = summary_df.sort_values("pct_of_respondents", ascending=True)
    text_labels = [f"{int(s)} ({p:.1f}% of resp.)" for s, p in zip(df_plot["selections"], df_plot["pct_of_respondents"])]

    fig = go.Figure(
        data=[
            go.Bar(
                y=df_plot["option"],
                x=df_plot["pct_of_respondents"],
                orientation="h",
                text=text_labels,
                textposition="outside",
                marker=dict(color=PALETTE_SECONDARY, line=dict(color="rgba(15,23,42,0.08)", width=1)),
                hovertemplate="<b>%{y}</b><br>Selections: %{customdata[0]}<br>% of Respondents: %{x:.2f}%<br>% of All Selections: %{customdata[1]:.2f}%<extra></extra>",
                customdata=list(zip(df_plot["selections"], df_plot["pct_of_selections"])),
            )
        ]
    )
    xmax = min(max(float(df_plot["pct_of_respondents"].max()) * 1.32, 20), 115)
    fig.update_xaxes(range=[0, xmax], title_text="% of Valid Respondents (may sum > 100%)")
    return _apply_clean_layout(fig, title, height=420, yaxis_title="")


def plot_yes_no_donut(summary_df: pd.DataFrame, title: str = "Overall Satisfaction (Yes / No)") -> go.Figure:
    """High-clarity Yes/No donut chart with center total annotation."""
    if summary_df is None or summary_df.empty:
        return _empty_fig(title, "No valid Yes/No responses available.")
    total = int(summary_df["count"].sum())
    colors = [YES_NO_COLORS.get(opt, PALETTE_PRIMARY) for opt in summary_df["option"]]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=summary_df["option"],
                values=summary_df["count"],
                hole=0.62,
                marker=dict(colors=colors, line=dict(color="#FFFFFF", width=3)),
                textinfo="label+percent",
                textfont=dict(size=14),
                hovertemplate="<b>%{label}</b><br>Responses: %{value}<br>Share: %{percent}<extra></extra>",
            )
        ]
    )
    fig.add_annotation(
        text=f"<b>n = {total}</b><br><span style='font-size:11px;color:#64748B'>Valid Votes</span>",
        x=0.5, y=0.5, showarrow=False, font=dict(size=18, color="#0F172A"),
    )
    return _apply_clean_layout(fig, title, height=390)


def plot_rating_distribution(dist_df: pd.DataFrame, title: str = "Satisfaction Rating Distribution", is_likert: bool = True) -> go.Figure:
    """Bar/histogram distribution for Likert (1-5) or numerical (0-10) ratings."""
    if dist_df is None or dist_df.empty:
        return _empty_fig(title, "No valid rating responses available.")
    colors = LIKERT_COLORS[: len(dist_df)] if is_likert and len(dist_df) == 5 else [PALETTE_PRIMARY] * len(dist_df)
    text_labels = [f"{int(c)} ({p:.1f}%)" for c, p in zip(dist_df["count"], dist_df["percentage"])]
    fig = go.Figure(
        data=[
            go.Bar(
                x=dist_df["label"] if is_likert else dist_df["rating"].astype(str),
                y=dist_df["count"],
                text=text_labels,
                textposition="outside",
                marker=dict(color=colors),
                hovertemplate="<b>%{x}</b><br>Count: %{y}<br>Share: %{customdata:.2f}%<extra></extra>",
                customdata=dist_df["percentage"],
            )
        ]
    )
    ymax = max(float(dist_df["count"].max()) * 1.2, 5)
    fig.update_yaxes(range=[0, ymax])
    return _apply_clean_layout(fig, title, height=390, xaxis_title="Rating", yaxis_title="Responses")


def plot_rating_boxplot(df: pd.DataFrame, group_col: str, rating_col: str = "satisfaction_rating", title: str = "Rating Distribution by Group") -> go.Figure:
    """Interactive boxplot comparing rating spread across groups."""
    if df is None or df.empty or group_col not in df.columns or rating_col not in df.columns:
        return _empty_fig(title, "Required columns unavailable.")
    sub = df[[group_col, rating_col]].copy()
    sub[rating_col] = pd.to_numeric(sub[rating_col], errors="coerce")
    sub = sub.dropna()
    if sub.empty:
        return _empty_fig(title, "No valid ratings available for grouping.")

    fig = px.box(
        sub,
        x=group_col,
        y=rating_col,
        color=group_col,
        points="outliers",
        color_discrete_sequence=CATEGORICAL_COLORS,
    )
    fig.update_layout(showlegend=False)
    return _apply_clean_layout(fig, title, height=410, xaxis_title=group_col.replace("_", " ").title(), yaxis_title=rating_col.replace("_", " ").title())


def plot_stacked_comparison(ct_pct: pd.DataFrame, title: str = "Stacked Percentage Comparison") -> go.Figure:
    """100% stacked bar chart from cross-tabulated row percentages."""
    if ct_pct is None or ct_pct.empty:
        return _empty_fig(title, "No qualifying groups available (check minimum group size).")
    fig = go.Figure()
    for i, col in enumerate(ct_pct.columns):
        color = TOOL_COLORS.get(str(col), CATEGORICAL_COLORS[i % len(CATEGORICAL_COLORS)])
        fig.add_trace(
            go.Bar(
                name=str(col),
                x=ct_pct.index.astype(str),
                y=ct_pct[col],
                marker_color=color,
                text=[f"{v:.0f}%" if v >= 8 else "" for v in ct_pct[col]],
                textposition="inside",
                hovertemplate="<b>%{x}</b> — " + str(col) + ": %{y:.1f}%<extra></extra>",
            )
        )
    fig.update_layout(barmode="stack")
    fig.update_yaxes(range=[0, 102], title_text="Share within Group (%)")
    return _apply_clean_layout(fig, title, height=430, xaxis_title="Group")


def plot_grouped_bar_comparison(ct_counts: pd.DataFrame, title: str = "Grouped Count Comparison") -> go.Figure:
    """Grouped bar chart of counts across categories."""
    if ct_counts is None or ct_counts.empty:
        return _empty_fig(title, "No qualifying groups available.")
    fig = go.Figure()
    for i, col in enumerate(ct_counts.columns):
        color = TOOL_COLORS.get(str(col), CATEGORICAL_COLORS[i % len(CATEGORICAL_COLORS)])
        fig.add_trace(
            go.Bar(
                name=str(col),
                x=ct_counts.index.astype(str),
                y=ct_counts[col],
                marker_color=color,
                hovertemplate="<b>%{x}</b> — " + str(col) + ": %{y} votes<extra></extra>",
            )
        )
    fig.update_layout(barmode="group")
    return _apply_clean_layout(fig, title, height=420, xaxis_title="Group", yaxis_title="Responses")


def plot_trends_line(trend_df: pd.DataFrame, title: str = "Responses Over Time", show_cumulative: bool = False) -> go.Figure:
    """Interactive time-series line/area chart strictly computed from filtered data."""
    if trend_df is None or trend_df.empty:
        return _empty_fig(title, "No valid timestamped responses available.")

    y_col = "cumulative_responses" if show_cumulative else "responses"
    y_label = "Cumulative Responses" if show_cumulative else "Responses per Period"

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=trend_df["period_label"],
            y=trend_df[y_col],
            mode="lines+markers",
            name=y_label,
            line=dict(color=PALETTE_PRIMARY, width=2.8),
            marker=dict(size=6, color=PALETTE_SECONDARY),
            fill="tozeroy",
            fillcolor="rgba(55, 48, 163, 0.10)",
            hovertemplate="<b>%{x}</b><br>" + y_label + ": %{y}<extra></extra>",
        )
    )
    return _apply_clean_layout(fig, title, height=390, xaxis_title="Period", yaxis_title=y_label)


def plot_top_words_bar(top_words_df: pd.DataFrame, title: str = "Most Frequent Feedback Keywords", label_col: str = "word") -> go.Figure:
    """Horizontal bar chart of top feedback words or bigrams."""
    if top_words_df is None or top_words_df.empty:
        return _empty_fig(title, "No keywords available in filtered comments.")
    df_plot = top_words_df.head(15).sort_values("frequency", ascending=True)
    fig = go.Figure(
        data=[
            go.Bar(
                y=df_plot[label_col],
                x=df_plot["frequency"],
                orientation="h",
                text=df_plot["frequency"],
                textposition="outside",
                marker=dict(color=PALETTE_PRIMARY),
                hovertemplate="<b>%{y}</b><br>Mentions: %{x}<extra></extra>",
            )
        ]
    )
    xmax = max(float(df_plot["frequency"].max()) * 1.18, 5)
    fig.update_xaxes(range=[0, xmax])
    return _apply_clean_layout(fig, title, height=430, xaxis_title="Mentions", yaxis_title="")


def plot_sentiment_bar(sent_df: pd.DataFrame, title: str = "Heuristic Lexicon Sentiment Distribution (Model-Derived)") -> go.Figure:
    """Bar chart showing heuristic lexicon-based sentiment distribution."""
    if sent_df is None or sent_df.empty:
        return _empty_fig(title, "No comments available for sentiment estimation.")
    color_map = {"Positive": PALETTE_ACCENT, "Neutral": PALETTE_WARNING, "Negative": PALETTE_DANGER}
    colors = [color_map.get(s, PALETTE_PRIMARY) for s in sent_df["sentiment_label"]]
    text_labels = [f"{int(c)} ({p:.1f}%)" for c, p in zip(sent_df["count"], sent_df["percentage"])]
    fig = go.Figure(
        data=[
            go.Bar(
                x=sent_df["sentiment_label"],
                y=sent_df["count"],
                text=text_labels,
                textposition="outside",
                marker_color=colors,
                hovertemplate="<b>%{x}</b><br>Comments: %{y}<br>Share: %{customdata:.1f}%<extra></extra>",
                customdata=sent_df["percentage"],
            )
        ]
    )
    ymax = max(float(sent_df["count"].max()) * 1.2, 5)
    fig.update_yaxes(range=[0, ymax])
    return _apply_clean_layout(fig, title, height=360, xaxis_title="Heuristic Sentiment Label", yaxis_title="Comments")


def plot_question_completeness(summary_df: pd.DataFrame, title: str = "Question Completion Rates (%)") -> go.Figure:
    """Horizontal completeness bar chart across all survey questions."""
    if summary_df is None or summary_df.empty:
        return _empty_fig(title, "No question summary available.")
    df_plot = summary_df.sort_values("completion_rate_pct", ascending=True)
    labels = [f"{qid}: {qt.replace('_', ' ').title()}" for qid, qt in zip(df_plot["question_id"], df_plot["question_type"])]
    fig = go.Figure(
        data=[
            go.Bar(
                y=labels,
                x=df_plot["completion_rate_pct"],
                orientation="h",
                text=[f"{p:.1f}% ({int(v)})" for p, v in zip(df_plot["completion_rate_pct"], df_plot["valid_responses"])],
                textposition="outside",
                marker_color=PALETTE_ACCENT,
                hovertemplate="<b>%{y}</b><br>Completion: %{x:.1f}%<extra></extra>",
            )
        ]
    )
    fig.update_xaxes(range=[0, 134], title_text="Completion Rate (%)")
    return _apply_clean_layout(fig, title, height=360, yaxis_title="")


def _empty_fig(title: str, message: str) -> go.Figure:
    """Return a clean placeholder figure when filtered data has zero rows."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        x=0.5, y=0.5, showarrow=False,
        font=dict(size=14, color="#64748B"),
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return _apply_clean_layout(fig, title, height=320)
