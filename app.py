"""
==========================================================================================
 app.py — Streamlit entry point: Landing page + Onboarding wizard
------------------------------------------------------------------------------------------
 This is the file you run: `streamlit run app.py`.

 Flow:
   1. Landing page (hero banner + feature chips + "Get Started").
   2. Onboarding wizard (garden type, dimensions, sunlight, location, goals) — a
      4-step form mirroring the reference mockup's onboarding screen.
   3. Once onboarding is completed, the sidebar page links to Dashboard, Plant
      Recommendations, Garden Design, Care Plan, Calendar, and Settings become the
      primary way to navigate (Streamlit's native multi-page support via the
      `pages/` directory).

 app.py owns global page config, CSS injection, and session-state initialization;
 every other page imports state.init_session_state() and calls it first, so refreshing
 directly on any page still works correctly.
==========================================================================================
"""

import streamlit as st

from gardenai.config import CUSTOM_CSS, GARDEN_TYPES, SUNLIGHT_OPTIONS
from gardenai.state import init_session_state

st.set_page_config(
    page_title="GardenAI — Your AI Garden Planner",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
init_session_state()


# ==========================================================================================
# SIDEBAR (minimal until onboarding is complete)
# ==========================================================================================

with st.sidebar:
    st.markdown("### 🌿 GardenAI")
    st.caption("Your AI-powered garden planner.")
    st.divider()
    if st.session_state.onboarding["completed"]:
        st.success("Garden profile saved.")
        st.caption("Use the pages above to explore your dashboard, plant recommendations, design, care plan, and calendar.")
        if st.button("Edit garden details", use_container_width=True):
            st.session_state.onboarding["completed"] = False
            st.rerun()
    else:
        st.info("Complete onboarding to unlock your dashboard.")


# ==========================================================================================
# LANDING PAGE
# ==========================================================================================

if not st.session_state.onboarding["completed"]:
    st.markdown(
        """
        <div class="hero-banner">
            <h1>🌿 GardenAI</h1>
            <p>A cozy AI-powered companion that helps you design, plant, and care for
            your perfect garden — running entirely on your machine.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    chip_cols = st.columns(4)
    chips = [
        ("🤖", "AI-Powered", "Smart recommendations just for your garden"),
        ("🎯", "Personalized", "Plans tailored to your space and goals"),
        ("✨", "Easy to Use", "Beautiful, simple and intuitive experience"),
        ("🌱", "Sustainable", "Grow greener, live better"),
    ]
    for col, (icon, title, desc) in zip(chip_cols, chips):
        col.markdown(
            f'<div class="feature-chip"><h4>{icon} {title}</h4><p>{desc}</p></div>',
            unsafe_allow_html=True,
        )

    st.write("")
    st.markdown("##### Tell us about your garden")
    st.caption("Four quick questions, then your dashboard, plant picks, layout, and care plan are ready.")

    with st.form("onboarding_form"):
        step_cols = st.columns(2)
        with step_cols[0]:
            garden_type = st.selectbox("Garden Type", GARDEN_TYPES,
                                        index=GARDEN_TYPES.index(st.session_state.onboarding["garden_type"]))
            length_ft = st.number_input("Length (ft)", min_value=2, max_value=200,
                                         value=st.session_state.onboarding["length_ft"])
            width_ft = st.number_input("Width (ft)", min_value=2, max_value=200,
                                        value=st.session_state.onboarding["width_ft"])
        with step_cols[1]:
            sunlight = st.selectbox("Sunlight Exposure", SUNLIGHT_OPTIONS,
                                     index=SUNLIGHT_OPTIONS.index(st.session_state.onboarding["sunlight"]))
            location = st.text_input("Location", value=st.session_state.onboarding["location"])
            goal_text = st.text_area("What are you hoping to grow?",
                                      value=st.session_state.onboarding["goal_text"],
                                      placeholder="e.g. a shady woodland corner with ferns, or a sunny vegetable patch",
                                      height=88)

        submitted = st.form_submit_button("Get Started →", type="primary", use_container_width=True)

        if submitted:
            # Basic validation
            errors = []
            if sunlight not in SUNLIGHT_OPTIONS:
                errors.append("Selected sunlight option is invalid.")
            if length_ft <= 0 or width_ft <= 0:
                errors.append("Garden dimensions must be positive numbers.")
            if errors:
                for e in errors:
                    st.error(e)
            else:
                st.session_state.onboarding.update({
                    "garden_type": garden_type,
                    "length_ft": length_ft,
                    "width_ft": width_ft,
                    "sunlight": sunlight,
                    "location": location,
                    "goal_text": goal_text,
                    "completed": True,
                })
                st.balloons()
                st.rerun()

    st.write("")
    st.caption("Runs entirely locally — no account, no API key, no internet needed after install.")

else:
    st.markdown(
        f"""
        <div class="hero-banner">
            <h1>🌿 Welcome back, Plant Lover!</h1>
            <p>Your {st.session_state.onboarding['garden_type'].lower()} garden profile is saved.
            Open <b>Dashboard</b> from the sidebar to see your overview, or jump straight to
            Plant Recommendations, Garden Design, Care Plan, or Calendar.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.page_link("pages/1_Dashboard.py", label="Go to Dashboard →", icon="🏠")
