"""
==========================================================================================
 pages/4_Care_Plan.py — Care & Maintenance Plan
------------------------------------------------------------------------------------------
 Shows the CareAgent's output: a local weather note, and watering / fertilizing /
 pruning schedules broken into tabs, mirroring the reference mockup's Care Plan screen.
==========================================================================================
"""

import streamlit as st
import pandas as pd

from gardenai.config import CUSTOM_CSS
from gardenai.state import init_session_state
from gardenai.actions import generate_plan

st.set_page_config(page_title="Care Plan — GardenAI", page_icon="💧", layout="wide")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
init_session_state()

if not st.session_state.onboarding["completed"]:
    st.warning("Please complete onboarding first.")
    st.page_link("app.py", label="← Back to onboarding", icon="🌿")
    st.stop()

st.markdown(
    """
    <div class="page-banner">
        <h1>💧 Care & Maintenance Plan</h1>
        <p>Built by the Care Agent from each plant's needs, informed by today's local weather.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if st.session_state.last_plan is None:
    st.info("Generate a plan first to see your care schedule.")
    if st.button("Generate my garden plan", type="primary"):
        with st.spinner("Care Agent is working..."):
            generate_plan(grid_size=(6, 4))
        st.rerun()
    st.stop()

bundle = st.session_state.last_plan
weather = bundle["weather"]
schedule = bundle["schedule"]

w1, w2 = st.columns([1, 3])
with w1:
    st.markdown('<div class="cozy-card-sage">', unsafe_allow_html=True)
    st.metric("Today", f"{weather['temperature_c']}\u00b0C", weather["condition"])
    st.markdown('</div>', unsafe_allow_html=True)
with w2:
    st.markdown('<div class="cozy-card">', unsafe_allow_html=True)
    st.markdown(f"**Weather note for {weather['location']}:** {weather['advice']}")
    st.markdown('</div>', unsafe_allow_html=True)

st.write("")
tab_overview, tab_watering, tab_fertilizing, tab_pruning = st.tabs(
    ["Overview", "Watering", "Fertilizing", "Pruning"]
)

with tab_overview:
    df = pd.DataFrame([
        {"Plant": s["plant"].title(), "Water every": f"{s['watering_days']} day(s)",
         "Fertilize every": f"{s['fertilize_weeks']} week(s)", "Needs pruning": "Yes" if s["prune"] else "No"}
        for s in schedule
    ])
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.markdown("##### This Week's Tasks")
    upcoming_week = [t for t in bundle["upcoming_tasks"] if (t["date"] - bundle["upcoming_tasks"][0]["date"]).days < 7]
    for t in upcoming_week[:8]:
        icon = {"watering": "💧", "fertilizing": "🌿", "pruning": "✂️"}.get(t["type"], "•")
        st.markdown(f"{icon} **{t['task']}** \u2014 {t['date'].strftime('%b %d')}")

with tab_watering:
    for s in schedule:
        st.markdown(f"{s['emoji']} **{s['plant'].title()}** \u2014 water every **{s['watering_days']} day(s)**")

with tab_fertilizing:
    for s in schedule:
        st.markdown(f"{s['emoji']} **{s['plant'].title()}** \u2014 fertilize every **{s['fertilize_weeks']} week(s)**")

with tab_pruning:
    pruned = [s for s in schedule if s["prune"]]
    if pruned:
        for s in pruned:
            st.markdown(f"{s['emoji']} **{s['plant'].title()}** \u2014 prune as needed, remove dead leaves")
    else:
        st.caption("None of your current plants need regular pruning.")

st.write("")
st.page_link("pages/5_Calendar.py", label="View full calendar →", icon="📅")
