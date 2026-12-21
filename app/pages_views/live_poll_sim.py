"""Optional Local Simulated Live Polling Feature (no external hosting required)."""

from __future__ import annotations

import hashlib
from datetime import datetime

import pandas as pd
import streamlit as st

from app.components.ui_components import render_hero, render_kpi_card, render_section_title, render_warning_box
from src.analysis.poll_analyzer import analyze_rating, analyze_single_choice, analyze_yes_no
from src.config import LIVE_POLL_STORE_CSV, SURVEY_ID
from src.visualization.plotly_charts import plot_single_choice_bar, plot_yes_no_donut


def _load_local_store() -> pd.DataFrame:
    if LIVE_POLL_STORE_CSV.exists():
        return pd.read_csv(LIVE_POLL_STORE_CSV)
    return pd.DataFrame(
        columns=[
            "poll_id",
            "respondent_id",
            "timestamp",
            "region",
            "age_group",
            "study_track",
            "preferred_tool",
            "learning_resources",
            "overall_satisfied",
            "satisfaction_rating",
            "recommendation_score",
            "feedback_text",
        ]
    )


def render_live_poll_sim() -> None:
    render_hero(
        badge="LOCAL SIMULATED POLLING • DEMO EXTENSION",
        title="Local Simulated Live Poll",
        subtitle="Submit test poll responses directly in the app. Entries are validated, timestamped, stored locally in CSV, and immediately update the live demo charts below.",
    )
    render_warning_box(
        "Important Disclosure: This is a LOCAL SIMULATED polling feature for classroom/demo testing only. "
        "It is NOT a public online polling service and does NOT transmit data to any external server."
    )

    store_df = _load_local_store()
    if "submitted_poll_hashes" not in st.session_state:
        st.session_state["submitted_poll_hashes"] = set()

    col_form, col_live = st.columns([1.05, 1.1])

    with col_form:
        render_section_title("Submit a Local Demo Response")
        with st.form("local_live_poll_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                region = st.selectbox("Region", ["North", "South", "East", "West", "Central"])
                age_group = st.selectbox("Age Group", ["18–20", "21–24", "25–34", "35+"])
            with c2:
                study_track = st.selectbox("Study Track", ["Data Science", "Business Analytics", "Computer Science", "Commerce & Finance", "Other"])
                preferred_tool = st.selectbox("Q1: Preferred Tool", ["Python", "Excel", "Power BI", "Tableau", "R"])

            resources = st.multiselect(
                "Q2: Additional Learning Resources (Select all that apply)",
                ["YouTube Tutorials", "Interactive Notebooks", "Official Documentation", "Online Courses", "Study Groups", "Practice Projects"],
            )
            overall_sat = st.radio("Q3: Satisfied with your selected tool overall?", ["Yes", "No"], horizontal=True)
            sat_rating = st.slider("Q4: Resource Satisfaction (1–5 Likert)", min_value=1, max_value=5, value=4)
            rec_score = st.slider("Q5: Recommend to a fellow student? (0–10)", min_value=0, max_value=10, value=8)
            feedback = st.text_area("Q6: Suggested Improvement (optional, no personal info)", max_chars=400, placeholder="e.g., More beginner-friendly visualization exercises...")

            submitted = st.form_submit_button("Submit Local Poll Response", type="primary", use_container_width=True)

            if submitted:
                payload = f"{region}|{age_group}|{study_track}|{preferred_tool}|{'|'.join(sorted(resources))}|{overall_sat}|{sat_rating}|{rec_score}|{feedback.strip().lower()}"
                sub_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]

                if sub_hash in st.session_state["submitted_poll_hashes"]:
                    st.warning("Duplicate submission prevented: you already submitted this exact response in the current session.")
                else:
                    next_num = len(store_df) + 1
                    new_row = {
                        "poll_id": f"{SURVEY_ID}-SIM",
                        "respondent_id": f"SIM-{next_num:04d}",
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "region": region,
                        "age_group": age_group,
                        "study_track": study_track,
                        "preferred_tool": preferred_tool,
                        "learning_resources": "|".join(resources) if resources else "",
                        "overall_satisfied": overall_sat,
                        "satisfaction_rating": int(sat_rating),
                        "recommendation_score": int(rec_score),
                        "feedback_text": feedback.strip(),
                    }
                    updated = pd.concat([store_df, pd.DataFrame([new_row])], ignore_index=True)
                    LIVE_POLL_STORE_CSV.parent.mkdir(parents=True, exist_ok=True)
                    updated.to_csv(LIVE_POLL_STORE_CSV, index=False)
                    st.session_state["submitted_poll_hashes"].add(sub_hash)
                    st.success(f"Recorded anonymous demo vote **{new_row['respondent_id']}** locally at {new_row['timestamp']}!")
                    store_df = updated

    with col_live:
        render_section_title("Live Local Store Summary")
        if store_df.empty:
            st.info("No local simulated votes submitted yet. Use the form on the left to record your first demo vote!")
        else:
            mc = analyze_single_choice(store_df, "preferred_tool")
            yn = analyze_yes_no(store_df, "overall_satisfied")
            sat = analyze_rating(store_df, "satisfaction_rating", 1, 5, is_likert=True)

            k1, k2, k3 = st.columns(3)
            with k1:
                render_kpi_card("Local Votes", f"{len(store_df)}", "Stored in CSV", "primary")
            with k2:
                render_kpi_card("Avg Rating", f"{sat['mean']} / 5", "Q4 Likert mean", "accent")
            with k3:
                render_kpi_card("Yes Share", f"{yn['yes_pct']}%", f"n = {yn['valid_count']}", "sky")

            st.plotly_chart(plot_single_choice_bar(mc["summary_df"], "Local Simulated Votes by Tool"), use_container_width=True)
            st.plotly_chart(plot_yes_no_donut(yn["summary_df"], "Local Simulated Yes / No Share"), use_container_width=True)

            if st.button("Clear Local Simulated Store", use_container_width=True):
                if LIVE_POLL_STORE_CSV.exists():
                    LIVE_POLL_STORE_CSV.unlink()
                st.session_state["submitted_poll_hashes"] = set()
                st.rerun()
