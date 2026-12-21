"""Main Streamlit entrypoint for Poll Results Visualizer.

Run locally with:
    streamlit run app/main.py

Developed by Mohammad Tashfeen.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure project root is importable regardless of current working directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from app.components.state import init_session_state, render_sidebar_filters
from app.components.ui_components import render_footer
from app.pages_views.data_import import render_data_import
from app.pages_views.dataset_explorer import render_dataset_explorer
from app.pages_views.insights_reports import render_insights_reports
from app.pages_views.live_poll_sim import render_live_poll_sim
from app.pages_views.multiple_choice import render_multiple_choice
from app.pages_views.overview import render_overview
from app.pages_views.project_info import render_project_info
from app.pages_views.regional_demographic import render_regional_demographic
from app.pages_views.response_trends import render_response_trends
from app.pages_views.satisfaction import render_satisfaction
from app.pages_views.text_feedback import render_text_feedback
from app.pages_views.yes_no import render_yes_no
from src.config import APP_TITLE, DEMO_DISPLAY_NAME

PAGES = [
    "Overview Dashboard",
    "Data Import",
    "Dataset Explorer",
    "Multiple-Choice Analysis",
    "Yes/No Analysis",
    "Satisfaction Analysis",
    "Regional & Demographic",
    "Response Trends",
    "Text Feedback Analysis",
    "Insights & Reports",
    "Local Live Poll (Demo)",
    "Project Information",
]


def _load_theme_css() -> None:
    css_path = PROJECT_ROOT / "app" / "styles" / "theme.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def main() -> None:
    st.set_page_config(
        page_title=f"{APP_TITLE} — Survey Analytics",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    _load_theme_css()
    init_session_state()

    # Sidebar brand & demo user profile
    st.sidebar.markdown(
        f"""
        <div class="prv-sidebar-brand">
            <h2>Poll Results Visualizer</h2>
            <p>Guest / Demo &bull; {DEMO_DISPLAY_NAME}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Support optional query parameter navigation (?page=...) for clean deep-links & testing
    default_idx = 0
    qp_page = st.query_params.get("page")
    if qp_page and qp_page in PAGES:
        default_idx = PAGES.index(qp_page)

    page = st.sidebar.radio("Navigation", PAGES, index=default_idx, key="nav_page")
    st.sidebar.markdown("---")

    raw_df = st.session_state["raw_df"]
    clean_df = st.session_state["clean_df"]
    catalog_df = st.session_state["catalog_df"]
    cleaning_report = st.session_state["cleaning_report"]

    # Global sidebar filters (strictly applied to analytical views)
    filtered_df, filter_summary = render_sidebar_filters(clean_df)

    # Dispatch selected page
    if page == "Overview Dashboard":
        render_overview(filtered_df, catalog_df, filter_summary)
    elif page == "Data Import":
        render_data_import()
    elif page == "Dataset Explorer":
        render_dataset_explorer(raw_df, filtered_df, catalog_df, cleaning_report)
    elif page == "Multiple-Choice Analysis":
        render_multiple_choice(filtered_df, catalog_df)
    elif page == "Yes/No Analysis":
        render_yes_no(filtered_df, catalog_df)
    elif page == "Satisfaction Analysis":
        render_satisfaction(filtered_df, catalog_df)
    elif page == "Regional & Demographic":
        render_regional_demographic(filtered_df)
    elif page == "Response Trends":
        render_response_trends(filtered_df)
    elif page == "Text Feedback Analysis":
        render_text_feedback(filtered_df)
    elif page == "Insights & Reports":
        render_insights_reports(filtered_df, catalog_df, cleaning_report)
    elif page == "Local Live Poll (Demo)":
        render_live_poll_sim()
    elif page == "Project Information":
        render_project_info()

    render_footer()


if __name__ == "__main__":
    main()
