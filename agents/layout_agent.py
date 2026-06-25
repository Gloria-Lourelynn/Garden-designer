"""
==========================================================================================
 agents/layout_agent.py — ADK LayoutAgent
------------------------------------------------------------------------------------------
 Wraps garden layout logic in a Google ADK LlmAgent. When a Gemini key is present the
 agent can reason about plant placement and companion compatibility before calling the
 MCP tools. Without a key it falls back to the deterministic LayoutAgent from
 gardenai/agents.py, which is equally correct for local-only use.

 Security responsibility:
   • Only receives pre-validated plant lists (security layer already ran).
   • All arguments to MCP tools are validated inside the MCP server itself.
   • The agent never reads/writes files or makes network calls.
==========================================================================================
"""

from __future__ import annotations

import os
import json
import logging
from typing import Any

logger = logging.getLogger(__name__)

try:
    from google.adk.agents import LlmAgent
    from google.adk.models.lite_llm import LiteLlm
    _ADK_AVAILABLE = True
except ImportError:
    _ADK_AVAILABLE = False

from gardenai.agents import LayoutAgent as _HeuristicLayoutAgent


LAYOUT_AGENT_INSTRUCTION = """
You are the Garden Layout Agent for GardenAI.

Your job is to take a confirmed list of plants and arrange them into a garden bed.

Tools available:
  • check_plant_compatibility(plant_a, plant_b)  — verify companion compatibility
  • generate_garden_layout(plants, grid_cols, grid_rows) — produce the grid

Process:
1. For each pair of adjacent plants call check_plant_compatibility.
2. Re-order the plant list to minimise antagonistic neighbours.
3. Call generate_garden_layout with the ordered list and the requested grid size.
4. Return JSON:
   {
     "companion_results": [
       {"plant_a": "...", "plant_b": "...", "compatible": true/false, "note": "..."},
       ...
     ],
     "final_plants": ["<name>", ...],
     "grid_result": { <output from generate_garden_layout> }
   }

Output ONLY the JSON — no markdown, no extra text.
"""


def create_layout_agent(toolset=None) -> "LlmAgent | None":
    if not _ADK_AVAILABLE:
        return None
    if not os.environ.get("GOOGLE_API_KEY", "").strip():
        return None

    return LlmAgent(
        name="LayoutAgent",
        model=LiteLlm(model="gemini/gemini-2.0-flash"),
        description="Arranges plants into a garden bed, checking companion planting rules.",
        instruction=LAYOUT_AGENT_INSTRUCTION,
        tools=[toolset] if toolset else [],
        output_key="layout_result",
    )


class LayoutAgentAdapter:
    """
    Tries ADK LlmAgent; falls back to deterministic LayoutAgent.
    The orchestrator calls: adapter.design(plants, grid_size)
    """

    def __init__(self, mcp_server=None, toolset=None):
        self._mcp = mcp_server
        self._toolset = toolset
        self._adk_agent = create_layout_agent(toolset)
        self._heuristic = _HeuristicLayoutAgent(mcp_server) if mcp_server else None
        self.trace: list = []

    def design(self, plants: list[str], grid_size: tuple = (6, 4)) -> dict[str, Any]:
        if self._adk_agent is not None:
            try:
                return self._run_adk(plants, grid_size)
            except Exception as exc:
                logger.warning("ADK LayoutAgent failed (%s); using heuristic.", exc)

        if self._heuristic is not None:
            result = self._heuristic.design(plants, grid_size=grid_size)
            self.trace = result.get("trace", [])
            return result

        raise RuntimeError("LayoutAgent has no mcp_server.")

    def _run_adk(self, plants: list[str], grid_size: tuple) -> dict[str, Any]:
        from google.adk.runners import Runner
        from google.adk.sessions import InMemorySessionService
        from google.genai import types as genai_types

        session_service = InMemorySessionService()
        runner = Runner(
            agent=self._adk_agent,
            app_name="gardenai_layout",
            session_service=session_service,
        )
        session_service.create_session(
            app_name="gardenai_layout", user_id="local", session_id="layout_session"
        )

        prompt = json.dumps({
            "plants": plants,
            "grid_cols": grid_size[0],
            "grid_rows": grid_size[1],
        })
        message = genai_types.Content(
            role="user",
            parts=[genai_types.Part(text=prompt)],
        )

        raw_output = ""
        for event in runner.run(
            user_id="local", session_id="layout_session", new_message=message
        ):
            if event.is_final_response() and event.content:
                for part in event.content.parts:
                    if hasattr(part, "text"):
                        raw_output += part.text

        clean = raw_output.strip().lstrip("```json").rstrip("```").strip()
        parsed = json.loads(clean)

        # Ensure grid_result dates are native Python objects (not strings)
        return {
            "companion_results": parsed.get("companion_results", []),
            "final_plants": parsed.get("final_plants", plants),
            "grid_result": parsed.get("grid_result", {}),
            "trace": [],
        }
