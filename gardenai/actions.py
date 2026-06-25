"""
==========================================================================================
 actions.py — Shared cross-page actions
------------------------------------------------------------------------------------------
 Thin wiring layer so every page calls the same function instead of duplicating the
 security → orchestrator → scoring → journal sequence.

 Security flow (Task 3):
   User Input
       │
   check_request_text()        ← gardenai/security_layer.py
       │  (prompt injection detection, length check, empty check)
       │
   validate_layout_request()   ← gardenai/security_layer.py
       │  (grid size bounds, plant count bounds)
       │
   GardenOrchestratorAgent     ← agents/garden_agent.py
       │  (ADK multi-agent pipeline OR deterministic heuristic)
       │
   MCP Tools                   ← mcp/garden_server.py (real) or gardenai/mcp_server.py
       │
   validate_mcp_response()     ← gardenai/security_layer.py
       │  (response integrity check before UI render)
       │
   score_layout() + journal    ← gardenai/agents.py
==========================================================================================
"""

from datetime import datetime

import streamlit as st

# Security layer — all validation runs through here before agents see anything
from gardenai.security_layer import check_request_text, validate_layout_request
from gardenai.agents import score_layout
from gardenai.config import SUNLIGHT_TO_TIER


def build_request_text() -> str:
    """Builds the free-text 'vibe' the agents reason over, from onboarding answers."""
    ob = st.session_state.onboarding
    parts = [f"A {ob['garden_type'].lower()} garden", f"with {ob['sunlight'].lower()} of sunlight"]
    if ob.get("goal_text"):
        parts.append(ob["goal_text"])
    return ", ".join(parts) + "."


def generate_plan(grid_size: tuple = None) -> dict:
    """
    Runs the full security → orchestrator → scoring → journal pipeline and stores
    the result in session_state. Returns the same dict for immediate use.

    Security checks that happen here:
      1. check_request_text() — blocks injection/jailbreak attempts before agents run
      2. The orchestrator's MCP server validates all tool arguments internally
    """
    ob = st.session_state.onboarding
    vibe_text = build_request_text()
    grid_size = grid_size or (6, 4)

    st.session_state.total_runs += 1

    # ── Security gate ──────────────────────────────────────────────────────
    # Prevents prompt-injection text from reaching the ADK agents.
    check = check_request_text(vibe_text)
    if not check["passed"]:
        st.session_state.blocked_count += 1
        return {"blocked": True, "check": check}

    # ── Agent pipeline ─────────────────────────────────────────────────────
    orchestrator = st.session_state.orchestrator
    bundle = orchestrator.run_full_plan(vibe_text, grid_size=grid_size, location=ob.get("location", ""))
    bundle["quality"] = score_layout(bundle)

    # ── Journal (context memory) ───────────────────────────────────────────
    st.session_state.journal.append({
        "timestamp":     datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "vibe_text":     vibe_text,
        "theme":         bundle["intent"]["theme_label"],
        "final_plants":  bundle["final_plants"],
        "overall_score": bundle["quality"]["overall_score"],
        "mode":          bundle.get("mode", "heuristic"),
    })

    st.session_state.last_plan  = bundle
    st.session_state.last_trace = bundle["trace"]
    return {"blocked": False, "bundle": bundle}


def generate_custom_plan(selected_plants: list, grid_size: tuple) -> dict:
    """
    Builds a layout from the user's own plant picks (Custom Builder).
    Skips PlantAgent theme-detection but still runs:
      - Security validation (validate_layout_request)
      - LayoutAgent companion checks + grid placement
      - CareAgent watering/fertilizing schedule
      - Quality scoring

    Stores result in st.session_state.custom_plan. Does NOT touch last_plan
    or the journal until the user clicks "Apply as my garden plan".
    """
    ob = st.session_state.onboarding

    # ── Security gate ──────────────────────────────────────────────────────
    check = validate_layout_request(selected_plants, grid_size)
    if not check["valid"]:
        return {"blocked": True, "issues": check["issues"]}

    if not selected_plants:
        return {"blocked": True, "issues": ["Pick at least one plant to build a layout."]}

    st.session_state.total_runs += 1
    orchestrator = st.session_state.orchestrator
    mcp = orchestrator.mcp

    site_tiers = SUNLIGHT_TO_TIER.get(ob.get("sunlight"), ["full_sun"])
    sun_resp = mcp.call_tool(
        "tools/calculate_sunlight_needs",
        {"plants": selected_plants, "site_condition": site_tiers},
    )
    sunlight_result = sun_resp.get("result", {"matches": [], "mismatches": [], "fit_score": 0.0})

    layout_result = orchestrator.layout_agent.design(selected_plants, grid_size=grid_size)
    care_result   = orchestrator.care_agent.build_plan(
        layout_result["final_plants"], location=ob.get("location", "")
    )

    bundle = {
        "intent": {
            "theme_label":       "Custom Build",
            "site_condition_label": ", ".join(t.replace("_", " ") for t in site_tiers),
        },
        "sunlight_result":   sunlight_result,
        "recommendations":   [],
        "companion_results": layout_result["companion_results"],
        "final_plants":      layout_result["final_plants"],
        "grid_result":       layout_result["grid_result"],
        "weather":           care_result["weather"],
        "schedule":          care_result["schedule"],
        "upcoming_tasks":    care_result["upcoming_tasks"],
        "trace":             layout_result["trace"] + care_result["trace"],
        "mode":              "custom",
    }
    bundle["quality"] = score_layout(bundle)

    st.session_state.custom_plan             = bundle
    st.session_state.custom_selected_plants  = list(selected_plants)
    return {"blocked": False, "bundle": bundle}


def apply_custom_plan_as_main() -> None:
    """Promotes the current custom_plan to last_plan + journal."""
    bundle = st.session_state.custom_plan
    if bundle is None:
        return
    st.session_state.last_plan  = bundle
    st.session_state.last_trace = bundle["trace"]
    st.session_state.journal.append({
        "timestamp":     datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "vibe_text":     "(custom build)",
        "theme":         bundle["intent"]["theme_label"],
        "final_plants":  bundle["final_plants"],
        "overall_score": bundle["quality"]["overall_score"],
        "mode":          "custom",
    })
