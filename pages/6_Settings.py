"""
==========================================================================================
 pages/6_Settings.py — Settings & Under-the-hood
------------------------------------------------------------------------------------------
 Two things live here:
   1. Garden profile editing (re-runs onboarding values without leaving the app).
   2. A transparency panel: MCP tool registry, the last multi-agent reasoning trace
      (split-screen request/response), the journal/context-optimization dashboard,
      and a guardrail test sandbox. This consolidates what was previously a single
      "How it thinks" tab in the old single-page app.
==========================================================================================
"""

import json

import streamlit as st

from gardenai.config import CUSTOM_CSS, GARDEN_TYPES, SUNLIGHT_OPTIONS
from gardenai.state import init_session_state, reset_all_state
from gardenai.security_layer import check_request_text
from gardenai.agents import summarize_journal

st.set_page_config(page_title="Settings — GardenAI", page_icon="⚙️", layout="wide")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
init_session_state()

if not st.session_state.onboarding["completed"]:
    st.warning("Please complete onboarding first.")
    st.page_link("app.py", label="← Back to onboarding", icon="🌿")
    st.stop()

st.markdown(
    """
    <div class="page-banner">
        <h1>⚙️ Settings</h1>
        <p>Edit your garden profile, review your journal, or look under the hood at the agent system.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_profile, tab_journal, tab_inside = st.tabs(["🌿 Garden Profile", "📔 Garden Journal", "🔍 How it thinks"])

# ==========================================================================================
# GARDEN PROFILE
# ==========================================================================================

with tab_profile:
    ob = st.session_state.onboarding
    with st.form("settings_form"):
        c1, c2 = st.columns(2)
        with c1:
            garden_type = st.selectbox("Garden Type", GARDEN_TYPES, index=GARDEN_TYPES.index(ob["garden_type"]))
            length_ft = st.number_input("Length (ft)", min_value=2, max_value=200, value=ob["length_ft"])
            width_ft = st.number_input("Width (ft)", min_value=2, max_value=200, value=ob["width_ft"])
        with c2:
            sunlight = st.selectbox("Sunlight Exposure", SUNLIGHT_OPTIONS, index=SUNLIGHT_OPTIONS.index(ob["sunlight"]))
            location = st.text_input("Location", value=ob["location"])
            goal_text = st.text_area("What are you hoping to grow?", value=ob["goal_text"], height=88)

        if st.form_submit_button("Save changes", type="primary"):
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
                    "garden_type": garden_type, "length_ft": length_ft, "width_ft": width_ft,
                    "sunlight": sunlight, "location": location, "goal_text": goal_text,
                })
                st.success("Saved. Regenerate your plan from the Dashboard to see the changes reflected.")

    st.divider()
    if st.button("🗑️ Reset everything & start fresh"):
        reset_all_state()
        st.rerun()


# ==========================================================================================
# GARDEN JOURNAL (long-term memory + context token counter)
# ==========================================================================================

with tab_journal:
    history = st.session_state.journal
    if not history:
        st.info("Nothing here yet — generate a plan from the Dashboard and it'll show up here.")
    else:
        import pandas as pd
        st.dataframe(pd.DataFrame(history), use_container_width=True, hide_index=True)

        st.markdown("##### Context Optimization Dashboard")
        st.caption(
            "Older entries get folded into a short summary so the active context stays small, "
            "while recent designs stay in full detail. Token counts are a local estimate."
        )
        # If there's only one entry, avoid rendering a slider with identical min/max
        if len(history) <= 1:
            keep_full = 1
        else:
            keep_full = st.slider("Entries to keep in full detail", 1, len(history), value=min(2, len(history)))
        summary = summarize_journal(history, keep_full=keep_full)

        m1, m2, m3 = st.columns(3)
        m1.metric("Full detail size (est. tokens)", summary["raw_tokens"])
        m2.metric("Tidied size (est. tokens)", summary["optimized_tokens"])
        m3.metric("Space saved", f"{summary['savings_pct']}%")
        st.progress(min(1.0, summary["optimized_tokens"] / max(1, summary["raw_tokens"])))

        colL, colR = st.columns(2)
        with colL:
            st.markdown("**In full detail:**")
            for sess in summary["recent"]:
                st.markdown(f"- `{sess['timestamp']}` \u2014 {sess['theme']} ({len(sess['final_plants'])} plants, score {sess['overall_score']})")
        with colR:
            st.markdown("**Summarized:**")
            if summary["summarized"]:
                for chunk in summary["summarized"]:
                    st.markdown(f"- {chunk}")
            else:
                st.caption("Not enough history yet to summarize.")


# ==========================================================================================
# HOW IT THINKS (MCP registry, multi-agent trace, guardrail sandbox)
# ==========================================================================================

with tab_inside:
    # Show active intelligence mode
    adk_on = st.session_state.get("adk_mode", False)
    if adk_on:
        st.success("🤖 **ADK mode active** — Gemini agents coordinate Plant, Layout, and Care agents via the real MCP server (mcp/garden_server.py over stdio).")
    else:
        st.info(
            "⚙️ **Heuristic mode** — running the deterministic agent pipeline locally. "
            "Add a  to  and restart to enable ADK + Gemini agents.",
        )

    st.markdown("**MCP tool registry (live discovery)**")
    with st.expander("View tools/list response from GardenMCPServer"):
        st.markdown(
            "<div class='json-panel'>" + json.dumps(st.session_state.mcp_server.list_tools(), indent=2) + "</div>",
            unsafe_allow_html=True,
        )

    st.divider()
    st.markdown("**Multi-agent reasoning trace (most recent plan)**")
    if not st.session_state.last_trace:
        st.info("Generate a plan first to see the full reasoning trail.")
    else:
        trace = st.session_state.last_trace
        max_idx = len(trace) - 1
        step_idx = st.slider("Step through the trace", 0, max_idx, 0)
        current = trace[step_idx]
        icon = {"thought": "💭", "action": "🔧", "observation": "🌱"}.get(current.phase, "•")
        st.markdown(
            f'<span class="pill pill-moss">{current.phase.capitalize()}</span> '
            f'<b>{current.agent}</b> &nbsp;\u00b7&nbsp; <code>{current.timestamp}</code>',
            unsafe_allow_html=True,
        )
        st.write(f"{icon} {current.content}")
        if current.tool_call:
            with st.expander("View raw MCP request / response"):
                st.markdown(
                    "<div class='json-panel'>" + json.dumps(current.tool_call, indent=2, default=str) + "</div>",
                    unsafe_allow_html=True,
                )

        st.markdown("**Full timeline**")
        import pandas as pd
        timeline_rows = []
        for i, s in enumerate(trace):
            exec_ms = None
            if s.tool_call and isinstance(s.tool_call, dict):
                exec_ms = s.tool_call.get("meta", {}).get("execution_time_ms")
            timeline_rows.append({
                "step": i + 1, "agent": s.agent, "phase": s.phase, "timestamp": s.timestamp,
                "tool": s.tool_call.get("tool", "") if s.tool_call else "",
                "exec_ms": exec_ms if exec_ms is not None else "", "content": s.content,
            })
        timeline_df = pd.DataFrame(timeline_rows)
        st.dataframe(
            timeline_df.style.apply(
                lambda row: ["background-color: #DCE3CB" if row["step"] == step_idx + 1 else "" for _ in row],
                axis=1,
            ),
            use_container_width=True, hide_index=True,
        )

    st.divider()
    st.markdown("**Quick security guardrail check**")
    st.caption(
        "The security layer (gardenai/security_layer.py) runs before every agent call. "
        "It blocks: prompt-injection ('ignore previous instructions'), jailbreak patterns "
        "('act as DAN'), shell/SQL injection via tool arguments, and oversized payloads. "
        "Try a normal or unusual input below to see it in action."
    )
    test_input = st.text_area("Test a request:", placeholder="e.g. a normal garden description, or something unusual", height=70)
    if st.button("Run security check"):
        if test_input.strip():
            chk = check_request_text(test_input)
            if chk["passed"]:
                st.success("This would be accepted and planned normally.")
            else:
                st.error("This would be turned away.")
                if chk["flagged_patterns"]:
                    st.caption("Reason: phrasing that looks like it's trying to override how the agents work, rather than describe a garden.")
                elif chk["too_long"]:
                    st.caption("Reason: too long (over 600 characters).")
                elif chk["empty"]:
                    st.caption("Reason: empty input.")
        else:
            st.warning("Type something to test first.")

    st.divider()
    st.caption(
        "Everything above runs locally \u2014 a small built-in plant knowledge base, an MCP tool "
        "server, a 4-agent ADK system (Plant, Layout, Care, Orchestrator), and guardrail checks "
        "before anything gets shown to you. No external services involved."
    )
