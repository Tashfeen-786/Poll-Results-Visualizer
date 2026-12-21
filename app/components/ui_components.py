"""Reusable HTML/CSS presentation components for Poll Results Visualizer."""

from __future__ import annotations

import html
from typing import Any, Dict

import streamlit as st

from src.config import AUTHOR_NAME


def render_hero(badge: str, title: str, subtitle: str) -> None:
    """Render a branded top hero banner."""
    st.markdown(
        f"""
        <div class="prv-hero">
            <div class="prv-hero-badge">{html.escape(badge)}</div>
            <h1>{html.escape(title)}</h1>
            <p>{html.escape(subtitle)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: Any, subtitle: str = "", variant: str = "primary") -> None:
    """Render a styled KPI metric card."""
    cls = "prv-kpi-card" if variant == "primary" else f"prv-kpi-card {variant}"
    st.markdown(
        f"""
        <div class="{cls}">
            <div class="prv-kpi-label">{html.escape(str(label))}</div>
            <div class="prv-kpi-value">{html.escape(str(value))}</div>
            <div class="prv-kpi-sub">{html.escape(str(subtitle))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_title(title: str) -> None:
    """Render a clean accented section heading."""
    st.markdown(f'<div class="prv-section-title">{html.escape(title)}</div>', unsafe_allow_html=True)


def render_note(text: str) -> None:
    """Render an informational blue callout."""
    st.markdown(f'<div class="prv-note">{html.escape(text)}</div>', unsafe_allow_html=True)


def render_warning_box(text: str) -> None:
    """Render a subtle amber caution callout."""
    st.markdown(f'<div class="prv-warn">{html.escape(text)}</div>', unsafe_allow_html=True)


def render_insight_card(ins: Dict[str, Any]) -> None:
    """Render a transparent structured insight card."""
    st.markdown(
        f"""
        <div class="prv-insight-card">
            <span class="prv-pill">{html.escape(str(ins.get('category', 'Insight')))}</span>
            <div class="prv-insight-title">{html.escape(str(ins.get('title', '')))}</div>
            <div class="prv-insight-value">{html.escape(str(ins.get('actual_value', '')))} &bull; <span style="color:#64748b;font-weight:500;">n = {ins.get('valid_n', 0)}</span></div>
            <div class="prv-insight-body">
                <p><strong>Finding:</strong> {html.escape(str(ins.get('finding', '')))}</p>
                <p><strong>Interpretation:</strong> {html.escape(str(ins.get('interpretation', '')))}</p>
                <p><strong>Possible Explanation:</strong> {html.escape(str(ins.get('possible_explanation', '')))}</p>
                <p><strong>Recommendation:</strong> {html.escape(str(ins.get('recommendation', '')))}</p>
            </div>
            <div class="prv-insight-ctx">{html.escape(str(ins.get('context', '')))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    """Render consistent footer with exact required author credit."""
    st.markdown(
        f"""
        <div class="prv-footer">
            <strong>Poll Results Visualizer</strong> &bull; Local CPU-Friendly Survey Analytics Platform &bull;
            <strong>Developed by {html.escape(AUTHOR_NAME)}</strong><br/>
            <span style="font-size:0.76rem;">Synthetic demo data clearly labeled &bull; No real PII collected &bull; Copyright &copy; 2026 {html.escape(AUTHOR_NAME)}. All Rights Reserved.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
