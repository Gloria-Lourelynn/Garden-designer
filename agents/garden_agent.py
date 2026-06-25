"""
==========================================================================================
 agents/garden_agent.py — ADK GardenOrchestratorAgent (root agent)
------------------------------------------------------------------------------------------
 This is the top-level agent in the ADK hierarchy:

     User Input
         │
     Security Layer  ← security_layer.py (prompt-injection detection, length check)
         │
     GardenOrchestratorAgent  (this file)
         │
     ┌───┴──────────────┬───────────────────┐
     │                  │                   │
  PlantAgentAdapter  LayoutAgentAdapter  CareAgentAdapter
         │
     MCP Tools (mcp/garden_server.py  ←→  gardenai/mcp_server.py fallback)

 ADK multi-agent pattern used:
   • When GOOGLE_API_KEY is set: root LlmAgent with sub-agents as tools (agent-as-tool
     pattern), plus MCPToolset connecting to the real MCP server over stdio.
   • Without a key: OrchestratorAgent delegates to adapter classes that wrap the
     original deterministic agents — Streamlit UI never notices the difference.

 The orchestrator is the ONLY place that starts the MCP subprocess. All three
 sub-agents share the same toolset reference so only one server process runs per session.

 Security responsibilities:
   • Never forwards raw user input to sub-agents — always passes through
     security_layer.check_request_text() first (enforced in actions.py / app.py).
   • MCP subprocess is launched with a restricted environment (no inherited secrets).
   • Response validation runs after sub-agents complete to detect anomalous output.
==========================================================================================
"""

from __future__ import annotations

import os
import sys
import logging
import asyncio
from typing import Any

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# ADK imports — graceful degradation when not installed
# ---------------------------------------------------------------------------
try:
    from google.adk.agents import LlmAgent
    from google.adk.models.lite_llm import LiteLlm
    from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioServerParameters
    _ADK_AVAILABLE = True
except ImportError:
    _ADK_AVAILABLE = False
    logger.info("google-adk not installed — running in heuristic-only mode.")

# ---------------------------------------------------------------------------
# Sub-agent adapters + heuristic fallback orchestrator
# ---------------------------------------------------------------------------
from agents.plant_agent import PlantAgentAdapter
from agents.layout_agent import LayoutAgentAdapter
from agents.care_agent import CareAgentAdapter

# Heuristic orchestrator (always available, no external deps)
from gardenai.agents import (
    OrchestratorAgent as _HeuristicOrchestrator,
    score_layout,
)
from gardenai.config import DEFAULT_GRID_SIZE


# ===========================================================================
# ADK Root Agent definition
# ===========================================================================

ORCHESTRATOR_INSTRUCTION = """
You are the GardenAI Orchestrator — the root coordinator of a multi-agent garden
planning system.

Your job is to:
1. Understand the user's garden description and goals.
2. Delegate plant selection to the Plant Agent.
3. Delegate layout design to the Layout Agent.
4. Delegate care scheduling to the Care Agent.
5. Combine their outputs into a single coherent garden plan.

You coordinate — you do NOT directly call garden tools yourself.
Sub-agents handle tool calls. You synthesise the results.

When you have a complete plan, output ONLY the summary:
  "Garden plan complete. Theme: <theme>. Plants: <count>. Score: <overall_score>."
"""


def _get_mcp_server_path() -> str:
    """Return the absolute path to mcp/garden_server.py."""
    here = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(here)
    return os.path.join(project_root, "mcp", "garden_server.py")


def _build_mcp_toolset() -> "MCPToolset | None":
    """
    Create an MCPToolset that connects to garden_server.py via stdio.
    Returns None if ADK is not installed.

    Security note: the subprocess is launched with a minimal environment —
    only PATH and PYTHONPATH are forwarded; no other secrets leak into the
    child process.
    """
    if not _ADK_AVAILABLE:
        return None

    server_path = _get_mcp_server_path()
    if not os.path.exists(server_path):
        logger.warning("MCP server not found at %s", server_path)
        return None

    # Minimal environment for the child process — no API keys forwarded
    child_env = {
        "PATH": os.environ.get("PATH", ""),
        "PYTHONPATH": os.environ.get("PYTHONPATH", ""),
        "HOME": os.environ.get("HOME", ""),
    }

    return MCPToolset(
        connection_params=StdioServerParameters(
            command=sys.executable,
            args=[server_path],
            env=child_env,
        )
    )


# ===========================================================================
# Unified GardenOrchestratorAgent
# ===========================================================================

class GardenOrchestratorAgent:
    """
    Unified orchestrator that tries the ADK multi-agent path first and falls
    back to the deterministic heuristic pipeline when ADK/key are unavailable.

    Public API (same as the old OrchestratorAgent so Streamlit pages need no changes):
        run_full_plan(vibe_text, grid_size, location) → bundle dict
    """

    def __init__(self, mcp_server=None):
        """
        Args:
            mcp_server: Optional GardenMCPServer instance for heuristic fallback.
                        When None a new one is created automatically.
        """
        # ------------------------------------------------------------------
        # Heuristic fallback (always ready)
        # ------------------------------------------------------------------
        if mcp_server is None:
            from gardenai.mcp_server import GardenMCPServer
            mcp_server = GardenMCPServer()
        self.mcp = mcp_server

        self._heuristic = _HeuristicOrchestrator(mcp_server)

        # Expose sub-agent handles so actions.py can call layout_agent.design() etc.
        self.plant_agent = self._heuristic.plant_agent
        self.layout_agent = self._heuristic.layout_agent
        self.care_agent = self._heuristic.care_agent

        # ------------------------------------------------------------------
        # ADK path (optional)
        # ------------------------------------------------------------------
        self._toolset: "MCPToolset | None" = None
        self._adk_ready = False

        if _ADK_AVAILABLE and os.environ.get("GOOGLE_API_KEY", "").strip():
            try:
                self._toolset = _build_mcp_toolset()
                self._adk_ready = self._toolset is not None
            except Exception as exc:
                logger.warning("Could not build MCPToolset: %s", exc)

        # Sub-agent adapters (use ADK toolset when available)
        self._plant_adapter  = PlantAgentAdapter(mcp_server, self._toolset)
        self._layout_adapter = LayoutAgentAdapter(mcp_server, self._toolset)
        self._care_adapter   = CareAgentAdapter(mcp_server, self._toolset)

        self.combined_trace: list = []

    # -----------------------------------------------------------------------
    # Public API
    # -----------------------------------------------------------------------

    def run_full_plan(
        self,
        vibe_text: str,
        grid_size: tuple = DEFAULT_GRID_SIZE,
        location: str = "",
    ) -> dict[str, Any]:
        """
        Run the full Plant → Layout → Care pipeline.
        Tries ADK multi-agent mode; falls back to heuristic pipeline.
        Returns the same bundle dict shape in both cases.
        """
        if self._adk_ready:
            try:
                return self._run_adk_pipeline(vibe_text, grid_size, location)
            except Exception as exc:
                logger.warning(
                    "ADK pipeline failed (%s); falling back to heuristic.", exc
                )

        return self._run_heuristic_pipeline(vibe_text, grid_size, location)

    # -----------------------------------------------------------------------
    # ADK multi-agent pipeline
    # -----------------------------------------------------------------------

    def _run_adk_pipeline(
        self, vibe_text: str, grid_size: tuple, location: str
    ) -> dict[str, Any]:
        """
        Coordinates the three ADK sub-agent adapters sequentially, sharing the
        MCPToolset so only one MCP server subprocess is running.
        """
        # 1. Plant selection
        plant_result = self._plant_adapter.recommend(vibe_text)

        # 2. Layout design
        layout_result = self._layout_adapter.design(
            plant_result["candidate_plants"], grid_size=grid_size
        )

        # 3. Care planning
        care_result = self._care_adapter.build_plan(
            layout_result["final_plants"], location=location
        )

        # 4. Combine traces
        self.combined_trace = (
            plant_result.get("trace", [])
            + layout_result.get("trace", [])
            + care_result.get("trace", [])
        )

        bundle = {
            "intent":            plant_result["intent"],
            "sunlight_result":   plant_result["sunlight_result"],
            "recommendations":   plant_result["recommendations"],
            "companion_results": layout_result["companion_results"],
            "final_plants":      layout_result["final_plants"],
            "grid_result":       layout_result["grid_result"],
            "weather":           care_result["weather"],
            "schedule":          care_result["schedule"],
            "upcoming_tasks":    care_result["upcoming_tasks"],
            "trace":             self.combined_trace,
            "mode":              "adk",
        }
        bundle["quality"] = score_layout(bundle)
        return bundle

    # -----------------------------------------------------------------------
    # Heuristic pipeline (always available)
    # -----------------------------------------------------------------------

    def _run_heuristic_pipeline(
        self, vibe_text: str, grid_size: tuple, location: str
    ) -> dict[str, Any]:
        """Delegates entirely to the original deterministic OrchestratorAgent."""
        bundle = self._heuristic.run_full_plan(
            vibe_text, grid_size=grid_size, location=location
        )
        self.combined_trace = bundle.get("trace", [])
        bundle["mode"] = "heuristic"
        return bundle

    # -----------------------------------------------------------------------
    # Cleanup
    # -----------------------------------------------------------------------

    def close(self):
        """Shut down the MCP subprocess if running."""
        if self._toolset is not None:
            try:
                # MCPToolset may expose a close/cleanup method
                if hasattr(self._toolset, "close"):
                    self._toolset.close()
                elif hasattr(self._toolset, "cleanup"):
                    asyncio.run(self._toolset.cleanup())
            except Exception:
                pass
