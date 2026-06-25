"""
==========================================================================================
 pages/2_Plant_Recommendations.py — Plant Recommendations
------------------------------------------------------------------------------------------
 Shows the PlantAgent's recommendation list as cards with a match-score bar, mirroring
 the reference mockup. Includes a simple category filter.
==========================================================================================
"""

import streamlit as st

from gardenai.config import CUSTOM_CSS, PLANT_DATABASE
from gardenai.state import init_session_state
from gardenai.actions import generate_plan

st.set_page_config(page_title="Plant Recommendations — GardenAI", page_icon="🌱", layout="wide")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
init_session_state()

if not st.session_state.onboarding["completed"]:
    st.warning("Please complete onboarding first.")
    st.page_link("app.py", label="← Back to onboarding", icon="🌿")
    st.stop()

st.markdown(
    """
    <div class="page-banner">
        <h1>🌱 Plant Recommendations</h1>
        <p>Chosen by the Plant Agent based on your garden's light and your goals.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if st.session_state.last_plan is None:
    st.info("Generate a plan first to see recommendations.")
    if st.button("Generate my garden plan", type="primary"):
        with st.spinner("Plant Agent is working..."):
            generate_plan(grid_size=(6, 4))
        st.rerun()
    st.stop()

bundle = st.session_state.last_plan
recs = bundle["recommendations"]

filter_col, regen_col = st.columns([3, 1])
with filter_col:
    seasons = sorted({PLANT_DATABASE.get(r["plant"], {}).get("season", "unknown") for r in recs})
    season_filter = st.multiselect("Filter by season", seasons, default=seasons)
with regen_col:
    st.write("")
    if st.button("🔄 Refresh picks", use_container_width=True):
        with st.spinner("Plant Agent is working..."):
            generate_plan(grid_size=(6, 4))
        st.rerun()

st.caption(f"Detected style: **{bundle['intent']['theme_label']}** \u00b7 light: {bundle['intent']['site_condition_label']}")
st.write("")

filtered = [r for r in recs if PLANT_DATABASE.get(r["plant"], {}).get("season", "unknown") in season_filter]

cols = st.columns(3)
for i, r in enumerate(filtered):
    info = PLANT_DATABASE.get(r["plant"], {})
    with cols[i % 3]:
        st.markdown(
            f"""
            <div class="plant-card">
                <span class="plant-emoji">{r['emoji']}</span>
                <span class="pill pill-moss" style="float:right;">{info.get('season','').title()}</span>
                <h4 style="margin:8px 0 2px 0; font-family:'Lora',serif; color:var(--coffee-deep);">{r['plant'].title()}</h4>
                <p style="margin:0; color:var(--muted); font-size:0.85rem;">{r['description']}</p>
                <div class="match-bar-track"><div class="match-bar-fill" style="width:{r['match_score']}%;"></div></div>
                <p style="margin:4px 0 0 0; font-size:0.8rem; color:var(--moss-deep); font-weight:600;">Match Score: {r['match_score']}%</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

if not filtered:
    st.info("No plants match the selected filter.")

st.write("")
st.page_link("pages/3_Garden_Design.py", label="Continue to Garden Design →", icon="🪴")
