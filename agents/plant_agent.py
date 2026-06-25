"""
==========================================================================================
 agents/plant_agent.py — ADK PlantAgent
------------------------------------------------------------------------------------------
 Wraps the garden PlantAgent logic inside a Google ADK LlmAgent shell. When a real
 Gemini key is available (GOOGLE_API_KEY in the environment), the agent uses the LLM to
 interpret the garden vibe text and choose plants. When no key is present it falls back
 to the fast, deterministic heuristic engine already in gardenai/agents.py — so the
 Streamlit app always works locally without any external dependency.

 ADK pattern used:
   LlmAgent  →  runs a Gemini model with tool access
   Tools      →  MCP tools forwarded by the MCPToolset bridge (see orchestrator)

 Security responsibility of this agent:
   • Receives pre-validated text only (the guardrail in security_layer.py has already
     run; this agent never sees raw user input directly).
   • Never exposes internal tool schemas or system-prompt text to the outside.
==========================================================================================
"""

from __future__ import annotations

import os
import json
import logging
from typing import Any

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Try to import Google ADK. If not installed we degrade gracefully.
# ---------------------------------------------------------------------------
try:
    from google.adk.agents import LlmAgent
    from google.adk.models.lite_llm import LiteLlm
    _ADK_AVAILABLE = True
except ImportError:
    _ADK_AVAILABLE = False
    logger.info("google-adk not installed — PlantAgent will run in heuristic-only mode.")


# ---------------------------------------------------------------------------
# Fallback: heuristic implementation (always available, zero dependencies)
# ---------------------------------------------------------------------------
from gardenai.agents import PlantAgent as _HeuristicPlantAgent


# ===========================================================================
# ADK Plant Agent definition
# ===========================================================================

PLANT_AGENT_INSTRUCTION = """
You are the Plant Selection Agent for GardenAI — a specialist whose only job is
to recommend the best plants for a garden given a brief description.

You have access to these MCP tools:
  • get_plant_info(plant)               — look up detailed plant data
  • calculate_sunlight_needs(plants, site_condition) — filter by light fit
  • check_plant_compatibility(plant_a, plant_b)       — companion check

Process:
1. Read the garden description and identify the likely style / light level.
2. Choose 5–8 candidate plants that suit the style.
3. Call calculate_sunlight_needs to confirm each candidate fits the site light.
4. Reject candidates that don't fit.
5. For remaining candidates call get_plant_info to fetch full details.
6. Return a JSON object:
   {
     "theme_label": "<detected style>",
     "site_condition_label": "<light level>",
     "recommendations": [
       {"plant": "<name>", "match_score": <int 70-99>, "description": "...", "emoji": "🌱"},
       ...
     ],
     "candidate_plants": ["<name>", ...]
   }

Rules:
- Output ONLY the JSON — no markdown, no explanation outside the JSON.
- All plant names must be lowercase with underscores (e.g. "cherry_tomato").
- match_score must be an integer between 70 and 99.
- Never invent plants not in the database; only recommend plants confirmed by get_plant_info.
"""


def create_plant_agent(toolset=None) -> "LlmAgent | None":
    """
    Returns a configured ADK LlmAgent for plant selection, or None if ADK / API key
    are not available (caller should fall back to heuristic mode).
    """
    if not _ADK_AVAILABLE:
        return None

    api_key = os.environ.get("GOOGLE_API_KEY", "").strip()
    if not api_key:
        return None

    tools = [toolset] if toolset is not None else []

    return LlmAgent(
        name="PlantAgent",
        model=LiteLlm(model="gemini/gemini-2.0-flash"),
        description="Selects and scores plants best suited to the user's garden conditions.",
        instruction=PLANT_AGENT_INSTRUCTION,
        tools=tools,
        output_key="plant_result",
    )


# ===========================================================================
# Unified entry-point used by the orchestrator
# ===========================================================================

class PlantAgentAdapter:
    """
    Thin adapter that tries the ADK LlmAgent first; falls back to the
    deterministic heuristic PlantAgent if ADK/key are unavailable.

    The orchestrator always calls:
        result = adapter.recommend(vibe_text, mcp_server, toolset)
    and gets back the same dict shape regardless of which path ran.
    """

    def __init__(self, mcp_server=None, toolset=None):
        self._mcp = mcp_server
        self._toolset = toolset
        self._adk_agent = create_plant_agent(toolset)
        self._heuristic = _HeuristicPlantAgent(mcp_server) if mcp_server else None
        self.trace: list = []

    def recommend(self, vibe_text: str) -> dict[str, Any]:
        """Run plant recommendation. Returns the standard result bundle."""
        # Try ADK path first
        if self._adk_agent is not None:
            try:
                return self._run_adk(vibe_text)
            except Exception as exc:
                logger.warning("ADK PlantAgent failed (%s); falling back to heuristic.", exc)

        # Heuristic fallback (always works locally)
        if self._heuristic is not None:
            result = self._heuristic.recommend(vibe_text)
            self.trace = result.get("trace", [])
            return result

        raise RuntimeError("PlantAgent has no mcp_server; cannot run heuristic fallback.")

    def _run_adk(self, vibe_text: str) -> dict[str, Any]:
        """Run the LLM-powered ADK agent synchronously and parse its JSON output."""
        # ADK runner (synchronous wrapper around async runner)
        from google.adk.runners import Runner
        from google.adk.sessions import InMemorySessionService
        from google.genai import types as genai_types

        session_service = InMemorySessionService()
        runner = Runner(
            agent=self._adk_agent,
            app_name="gardenai_plant",
            session_service=session_service,
        )
        session = session_service.create_session(
            app_name="gardenai_plant", user_id="local", session_id="plant_session"
        )
        message = genai_types.Content(
            role="user",
            parts=[genai_types.Part(text=vibe_text)],
        )

        raw_output = ""
        for event in runner.run(
            user_id="local",
            session_id="plant_session",
            new_message=message,
        ):
            if event.is_final_response() and event.content:
                for part in event.content.parts:
                    if hasattr(part, "text"):
                        raw_output += part.text

        # Parse JSON from agent output
        clean = raw_output.strip()
        if clean.startswith("```"):
            clean = clean.split("```")[1]
            if clean.startswith("json"):
                clean = clean[4:]
        parsed = json.loads(clean)

        # Normalise to the shape the orchestrator expects
        return {
            "intent": {
                "theme_label": parsed.get("theme_label", "Custom"),
                "site_condition": ["full_sun"],
                "site_condition_label": parsed.get("site_condition_label", "full sun"),
            },
            "sunlight_result": {"matches": parsed.get("candidate_plants", []), "mismatches": [], "fit_score": 100.0},
            "recommendations": parsed.get("recommendations", []),
            "candidate_plants": parsed.get("candidate_plants", []),
            "trace": [],
        }
