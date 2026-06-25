"""
==========================================================================================
 pages/3_Garden_Design.py — Garden Design (Layout)
------------------------------------------------------------------------------------------
 Three tabs:
   🌱 Garden Map      — the Layout Agent's auto-generated bed (from onboarding answers).
   🪴 Plant List       — the same plants as a plain spec list (space, water, sun).
   🛠️ Custom Builder   — NEW: pick your own plants from the full local database
                          (500+ entries, grouped by category) and a bed size, and get a
                          layout built and scored the same way as the AI-recommended one.

 NOTE: the old "Grid display mode" selector (wrap-fit / scale-fit) has been removed —
 both options rendered the identical SVG bed, so it was a dead control. The bed is now
 always rendered the same way, via render.svg_for_grid.
==========================================================================================
"""

import streamlit as st

from gardenai.config import CUSTOM_CSS, PLANT_DATABASE, PLANTS_BY_CATEGORY, DEFAULT_GRID_SIZE
from gardenai.state import init_session_state
from gardenai.actions import generate_plan, generate_custom_plan, apply_custom_plan_as_main
from gardenai.agents import validate_layout_request
from gardenai.render import svg_for_grid

st.set_page_config(page_title="Garden Design — GardenAI", page_icon="🪴", layout="wide")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
init_session_state()

if not st.session_state.onboarding["completed"]:
    st.warning("Please complete onboarding first.")
    st.page_link("app.py", label="← Back to onboarding", icon="🌿")
    st.stop()

st.markdown(
    """
    <div class="page-banner">
        <h1>🪴 Your Garden Design</h1>
        <p>Laid out by the Layout Agent, checking companion compatibility before placing anything.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


def _plant_label(name: str) -> str:
    info = PLANT_DATABASE.get(name, {})
    return f"{info.get('emoji', '🌱')} {name.replace('_', ' ').title()} · {info.get('category', '')}"


def _render_bed_and_score(bundle: dict, ob: dict) -> None:
    """Shared bed-preview + companion notes + score panel, used by both the
    Garden Map tab (auto plan) and the Custom Builder tab (hand-picked plan)."""
    col_design, col_info = st.columns([2, 1])

    with col_design:
        st.markdown('<div class="cozy-card">', unsafe_allow_html=True)
        grid = bundle["grid_result"]["grid"]
        st.markdown(svg_for_grid(grid, cell_px=72, gap=8, padding=22), unsafe_allow_html=True)
        st.caption(f"{bundle['grid_result']['utilization_pct']}% of bed space used")
        st.markdown("**Plants in this design**")
        chip_html = " &nbsp; ".join(
            f'<span class="pill pill-terracotta">{PLANT_DATABASE.get(p, {}).get("emoji","🌱")} {p.replace("_"," ").title()}</span>'
            for p in bundle["final_plants"]
        )
        st.markdown(f'<div class="custom-chip-row">{chip_html}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_info:
        st.markdown('<div class="cozy-card-coffee">', unsafe_allow_html=True)
        st.markdown("**🌿 Design Info**")
        rows = len(bundle["grid_result"]["grid"])
        cols = len(bundle["grid_result"]["grid"][0]) if rows else 0
        i1, i2 = st.columns(2)
        i1.metric("🌱 Plants", len(bundle["final_plants"]))
        i2.metric("🪴 Cells", rows * cols)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="cozy-card">', unsafe_allow_html=True)
        st.markdown("**Companion Notes**")
        if bundle["companion_results"]:
            for c in bundle["companion_results"]:
                icon = "✅" if c["compatible"] else "⚠️"
                st.markdown(f"{icon} {c['note']}")
        else:
            st.caption("Only one plant selected — nothing to check yet.")
        st.markdown('</div>', unsafe_allow_html=True)

        q = bundle["quality"]
        st.markdown('<div class="cozy-card-sage">', unsafe_allow_html=True)
        st.markdown("**Design Score**")
        m1, m2 = st.columns(2)
        m1.metric("Sunlight fit", f"{q['sunlight_fit']}%")
        m2.metric("Companion fit", f"{q['companion_optimization']}%")
        m3, m4 = st.columns(2)
        m3.metric("Space use", f"{q['space_efficiency']}%")
        m4.metric("Sustainability", f"{q['sustainability_score']}")
        overall = q["overall_score"]
        st.write("")
        if overall >= 80:
            st.success(f"Overall: {overall} — a strong, well-balanced bed.")
        elif overall >= 60:
            st.warning(f"Overall: {overall} — solid, with room to fine-tune.")
        else:
            st.error(f"Overall: {overall} — worth adjusting plant choices or bed size.")
        st.markdown('</div>', unsafe_allow_html=True)


tab_map, tab_list, tab_custom = st.tabs(["🌱 Garden Map", "🪴 Plant List", "🛠️ Custom Builder"])

# ==========================================================================================
# TAB 1 — Garden Map (auto-generated, from onboarding answers)
# ==========================================================================================
with tab_map:
    with st.expander("⚙️ Bed dimensions"):
        with st.form("regenerate_bed_form"):
            gc1, gc2, gc3 = st.columns([1, 1, 1])
            grid_cols = gc1.slider("Width (plots)", 3, 12, DEFAULT_GRID_SIZE[0], key="auto_cols")
            grid_rows = gc2.slider("Depth (plots)", 3, 12, DEFAULT_GRID_SIZE[1], key="auto_rows")
            with gc3:
                st.write("")
                st.write("")
                submitted = st.form_submit_button("Regenerate design", type="primary", use_container_width=True)
            if submitted:
                check = validate_layout_request(["placeholder"], (grid_cols, grid_rows))
                if not check["valid"]:
                    for issue in check["issues"]:
                        st.error(issue)
                else:
                    with st.spinner("Layout Agent is working..."):
                        generate_plan(grid_size=(grid_cols, grid_rows))
                    st.rerun()

    if st.session_state.last_plan is None:
        st.info("Generate a plan first to see your design.")
        if st.button("Generate my garden plan", type="primary"):
            with st.spinner("Coordinating agents..."):
                generate_plan(grid_size=DEFAULT_GRID_SIZE)
            st.rerun()
    else:
        _render_bed_and_score(st.session_state.last_plan, st.session_state.onboarding)

# ==========================================================================================
# TAB 2 — Plant List (plain spec view of the same plants)
# ==========================================================================================
with tab_list:
    if st.session_state.last_plan is None:
        st.info("Generate a plan on the Garden Map tab first.")
    else:
        bundle = st.session_state.last_plan
        st.caption(f"{len(bundle['final_plants'])} plants in your current design.")
        for p in bundle["final_plants"]:
            info = PLANT_DATABASE.get(p, {})
            st.markdown(
                f"{info.get('emoji','🌱')} **{p.replace('_',' ').title()}** — "
                f"needs {info.get('space_sqft', 1)} sq ft, {info.get('water','medium')} water, "
                f"{info.get('sun','full_sun').replace('_',' ')}"
            )
            if info.get("description"):
                st.caption(info["description"])

# ==========================================================================================
# TAB 3 — Custom Builder (NEW): pick your own plants, build & score your own layout
# ==========================================================================================
with tab_custom:
    st.markdown(
        "Choose exactly which plants you want — from the full local database — "
        "and we'll check companion compatibility, lay them out, and score the result "
        "the same way an AI-recommended design is scored."
    )

    cat_options = ["All"] + sorted(PLANTS_BY_CATEGORY.keys())
    filter_col, size_col1, size_col2 = st.columns([1.4, 1, 1])
    with filter_col:
        category = st.selectbox("Filter by category", cat_options, key="custom_category_filter")
    with size_col1:
        custom_cols = st.slider("Width (plots)", 3, 12, DEFAULT_GRID_SIZE[0], key="custom_cols")
    with size_col2:
        custom_rows = st.slider("Depth (plots)", 3, 12, DEFAULT_GRID_SIZE[1], key="custom_rows")

    pool = PLANTS_BY_CATEGORY[category] if category != "All" else sorted(PLANT_DATABASE.keys())
    # Keep previously-selected plants even if they fall outside the current category
    # filter, so switching the filter never silently drops a pick.
    default_selection = [p for p in st.session_state.custom_selected_plants if p in pool] \
        or [p for p in st.session_state.custom_selected_plants if p in PLANT_DATABASE]
    options = sorted(set(pool) | set(st.session_state.custom_selected_plants))

    chosen = st.multiselect(
        "Choose plants for your garden",
        options=options,
        default=default_selection,
        format_func=_plant_label,
        key="custom_plant_multiselect",
    )
    st.session_state.custom_selected_plants = chosen

    if chosen:
        chip_html = " &nbsp; ".join(
            f'<span class="pill pill-moss">{_plant_label(p)}</span>' for p in chosen
        )
        st.markdown(f'<div class="custom-chip-row">{chip_html}</div>', unsafe_allow_html=True)
    else:
        st.caption("No plants selected yet — pick some above.")

    build_col, apply_col = st.columns([1, 1])
    with build_col:
        build_clicked = st.button("🌿 Build my custom garden", type="primary", use_container_width=True)
    with apply_col:
        apply_disabled = st.session_state.custom_plan is None
        if st.button("✅ Apply as my main garden plan", use_container_width=True, disabled=apply_disabled):
            apply_custom_plan_as_main()
            st.success("Applied! Your Dashboard, Care Plan, and Calendar now use this design.")

    if build_clicked:
        with st.spinner("Checking companions and laying out your custom bed..."):
            result = generate_custom_plan(chosen, (custom_cols, custom_rows))
        if result["blocked"]:
            for issue in result.get("issues", []):
                st.error(issue)
        else:
            st.toast("Custom garden built!", icon="🌿")

    if st.session_state.custom_plan is not None:
        st.write("")
        st.markdown("##### Your custom layout")
        _render_bed_and_score(st.session_state.custom_plan, st.session_state.onboarding)

st.page_link("pages/4_Care_Plan.py", label="Continue to Care Plan →", icon="💧")
