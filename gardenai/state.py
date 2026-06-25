"""
==========================================================================================
 state.py — Shared persistent session-state layer
------------------------------------------------------------------------------------------
 Every page calls init_session_state() first. This is the single place that defines what
 lives in st.session_state, so pages never silently disagree about key names. Nothing is
 written to disk — everything resets when the browser tab closes.

 Session state holds:
   - onboarding:         dict of the user's garden details from the onboarding wizard
   - mcp_server:         the single shared GardenMCPServer instance (in-process fallback)
   - orchestrator:       the single shared GardenOrchestratorAgent for this session
                         (uses ADK + real MCP server when GOOGLE_API_KEY is set;
                          falls back to heuristic pipeline without one)
   - last_plan:          the most recent full plan bundle
   - last_trace:         the most recent combined multi-agent reasoning trace
   - journal:            list of past plans (long-term memory / history)
   - custom_selected_plants: in-progress plant picks on the Custom Builder tab
   - custom_plan:        most recent Custom Builder bundle
   - blocked_count / total_runs: usage counters for the Dashboard
   - adk_mode:           bool — True when the ADK+Gemini path is active
==========================================================================================
"""

import os
import streamlit as st

from gardenai.mcp_server import GardenMCPServer


DEFAULT_ONBOARDING = {
    "completed":   False,
    "garden_type": "Backyard",
    "length_ft":   10,
    "width_ft":    8,
    "sunlight":    "5-6 hours (Light)",
    "location":    "New York, USA",
    "goal_text":   "",
}


def _make_orchestrator(mcp_server):
    """
    Create a GardenOrchestratorAgent.
    Uses the ADK path when GOOGLE_API_KEY is present; otherwise heuristic only.
    """
    try:
        # New ADK-aware orchestrator
        from agents.garden_agent import GardenOrchestratorAgent
        return GardenOrchestratorAgent(mcp_server)
    except Exception:
        # Absolute fallback: original heuristic orchestrator
        from gardenai.agents import OrchestratorAgent
        return OrchestratorAgent(mcp_server)


def init_session_state():
    if "onboarding" not in st.session_state:
        st.session_state.onboarding = dict(DEFAULT_ONBOARDING)
    if "mcp_server" not in st.session_state:
        st.session_state.mcp_server = GardenMCPServer()
    if "orchestrator" not in st.session_state:
        st.session_state.orchestrator = _make_orchestrator(st.session_state.mcp_server)
    if "last_plan" not in st.session_state:
        st.session_state.last_plan = None
    if "last_trace" not in st.session_state:
        st.session_state.last_trace = []
    if "journal" not in st.session_state:
        st.session_state.journal = []
    if "custom_selected_plants" not in st.session_state:
        st.session_state.custom_selected_plants = []
    if "custom_plan" not in st.session_state:
        st.session_state.custom_plan = None
    if "blocked_count" not in st.session_state:
        st.session_state.blocked_count = 0
    if "total_runs" not in st.session_state:
        st.session_state.total_runs = 0
    # Expose whether ADK is active so the UI can show a badge
    if "adk_mode" not in st.session_state:
        st.session_state.adk_mode = bool(os.environ.get("GOOGLE_API_KEY", "").strip())


def reset_all_state():
    # Cleanly shut down MCP subprocess if running
    orc = st.session_state.get("orchestrator")
    if orc is not None and hasattr(orc, "close"):
        try:
            orc.close()
        except Exception:
            pass

    st.session_state.onboarding            = dict(DEFAULT_ONBOARDING)
    st.session_state.mcp_server            = GardenMCPServer()
    st.session_state.orchestrator          = _make_orchestrator(st.session_state.mcp_server)
    st.session_state.last_plan             = None
    st.session_state.last_trace            = []
    st.session_state.journal               = []
    st.session_state.custom_selected_plants = []
    st.session_state.custom_plan           = None
    st.session_state.blocked_count         = 0
    st.session_state.total_runs            = 0
    st.session_state.adk_mode             = bool(os.environ.get("GOOGLE_API_KEY", "").strip())
