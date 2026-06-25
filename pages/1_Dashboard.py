"""
==========================================================================================
 pages/1_Dashboard.py — Dashboard (Overview)
------------------------------------------------------------------------------------------
 Landing point after onboarding. Shows quick stats (recommended plants, garden
 suitability score, tasks today, local weather), a small design preview, and an
 upcoming-tasks list — mirroring the reference mockup's dashboard screen.
==========================================================================================
"""

import streamlit as st

from gardenai.config import CUSTOM_CSS
from gardenai.state import init_session_state
from gardenai.actions import generate_plan
from gardenai.render import svg_for_grid

st.set_page_config(page_title="Dashboard — GardenAI", page_icon="🏠", layout="wide")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
init_session_state()

if not st.session_state.onboarding["completed"]:
    st.warning("Please complete onboarding first.")
    st.page_link("app.py", label="← Back to onboarding", icon="🌿")
    st.stop()

st.markdown(
    """
    <div class="page-banner">
        <h1>🏠 Welcome back, Plant Lover!</h1>
        <p>Here's what's happening in your garden today.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

ob = st.session_state.onboarding

# Show which intelligence mode is active
_mode = st.session_state.get("adk_mode", False)
if _mode:
    st.markdown(
        '<span style="background:#2D4A2D;color:#EBF3EB;padding:4px 12px;border-radius:20px;font-size:0.8rem;font-weight:600;">🤖 ADK + Gemini active</span>',
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        '<span style="background:#7A8674;color:#fff;padding:4px 12px;border-radius:20px;font-size:0.8rem;">⚙️ Heuristic mode (add GOOGLE_API_KEY to enable ADK)</span>',
        unsafe_allow_html=True,
    )
st.write("")

if st.session_state.last_plan is None:
    st.info("Generate your first plan to populate the dashboard.")
    if st.button("Generate my garden plan", type="primary"):
        with st.spinner("Coordinating Plant, Layout, and Care agents..."):
            generate_plan(grid_size=(6, 4))
        st.balloons()
        st.rerun()
    st.stop()

bundle = st.session_state.last_plan
quality = bundle["quality"]
weather = bundle["weather"]
upcoming = bundle["upcoming_tasks"]

# ---- Stat cards ----
c1, c2, c3, c4 = st.columns(4)
c1.metric("Recommended Plants", len(bundle["final_plants"]))
c2.metric("Garden Suitability", f"{quality['overall_score']}%")
tasks_today_count = len([t for t in upcoming if t["date"] == upcoming[0]["date"]]) if upcoming else 0
c3.metric("Tasks Today", tasks_today_count)
c4.metric("Weather", f"{weather['temperature_c']}\u00b0C", weather["condition"])

st.write("")
col_left, col_right = st.columns([1.3, 1])

with col_left:
    st.markdown('<div class="cozy-card">', unsafe_allow_html=True)
    st.markdown("**Your Garden Design Preview**")
    grid = bundle["grid_result"]["grid"]
    svg = svg_for_grid(grid, cell_px=56, gap=6, padding=14)
    st.markdown(svg, unsafe_allow_html=True)
    st.caption(
        f"{bundle['grid_result']['utilization_pct']}% of bed space used \u00b7 "
        f"{ob['length_ft']}\u00d7{ob['width_ft']} ft {ob['garden_type'].lower()}"
    )
    st.page_link("pages/3_Garden_Design.py", label="View full design →", icon="🪴")
    st.markdown('</div>', unsafe_allow_html=True)

with col_right:
    st.markdown('<div class="cozy-card-sage">', unsafe_allow_html=True)
    st.markdown("**Upcoming Tasks**")
    for t in upcoming[:5]:
        icon = {"watering": "💧", "fertilizing": "🌿", "pruning": "✂️"}.get(t["type"], "•")
        st.markdown(
            f"{icon} **{t['task']}** &nbsp; "
            f"<span style='color:#7A8674;font-size:0.85rem'>{t['date'].strftime('%b %d')}</span>",
            unsafe_allow_html=True,
        )
    st.page_link("pages/5_Calendar.py", label="View full calendar →", icon="📅")
    st.markdown('</div>', unsafe_allow_html=True)

st.write("")
st.markdown("##### Quick links")
nav_cols = st.columns(4)
nav_cols[0].page_link("pages/2_Plant_Recommendations.py", label="Plant Recommendations", icon="🌱")
nav_cols[1].page_link("pages/3_Garden_Design.py", label="Garden Design", icon="🪴")
nav_cols[2].page_link("pages/4_Care_Plan.py", label="Care Plan", icon="💧")
nav_cols[3].page_link("pages/5_Calendar.py", label="Calendar", icon="📅")

st.write("")
gen_col, stat_col = st.columns([1, 2])
with gen_col:
    if st.button("🔄 Re-generate plan with current garden details"):
        with st.spinner("Coordinating Plant, Layout, and Care agents..."):
            generate_plan(grid_size=(6, 4))
        st.rerun()
with stat_col:
    st.caption(
        f"This session: **{st.session_state.total_runs}** plan(s) generated, "
        f"**{st.session_state.blocked_count}** request(s) blocked by the security guardrail."
    )
