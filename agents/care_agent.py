"""
==========================================================================================
 agents/care_agent.py — ADK CareAgent
------------------------------------------------------------------------------------------
 Wraps care-plan generation in a Google ADK LlmAgent. With a Gemini key the agent
 interprets weather data and plant care needs to produce personalised watering,
 fertilizing, and pruning schedules. Without a key it falls back to the deterministic
 CareAgent from gardenai/agents.py.

 Security responsibility:
   • Only receives pre-validated plant lists (security layer has already run).
   • Location string is passed to the MCP weather tool which sanitises it internally.
   • No file I/O, no network calls outside the MCP server.
==========================================================================================
"""

from __future__ import annotations

import os
import json
import logging
from datetime import date, timedelta
from typing import Any

logger = logging.getLogger(__name__)

try:
    from google.adk.agents import LlmAgent
    from google.adk.models.lite_llm import LiteLlm
    _ADK_AVAILABLE = True
except ImportError:
    _ADK_AVAILABLE = False

from gardenai.agents import CareAgent as _HeuristicCareAgent


CARE_AGENT_INSTRUCTION = """
You are the Care Plan Agent for GardenAI.

Your job is to build a practical watering, fertilizing, and pruning schedule for a
list of garden plants, informed by local weather conditions.

Tools available:
  • get_weather_requirements(location)  — fetch local mock weather + advice
  • get_care_schedule(plants)           — generate a 14-day task schedule

Process:
1. Call get_weather_requirements for the given location.
2. Call get_care_schedule with the full plant list.
3. Adjust the schedule note using the weather advice (e.g. skip watering on rainy days).
4. Return JSON:
   {
     "weather": {
       "location": "...",
       "temperature_c": <float>,
       "condition": "...",
       "advice": "..."
     },
     "schedule": [ <entries from get_care_schedule> ],
     "upcoming_tasks": [ <tasks from get_care_schedule, with "date" as ISO string> ]
   }

Output ONLY the JSON — no markdown, no extra text.
"""


def create_care_agent(toolset=None) -> "LlmAgent | None":
    if not _ADK_AVAILABLE:
        return None
    if not os.environ.get("GOOGLE_API_KEY", "").strip():
        return None

    return LlmAgent(
        name="CareAgent",
        model=LiteLlm(model="gemini/gemini-2.0-flash"),
        description="Generates watering, fertilizing, and pruning schedules.",
        instruction=CARE_AGENT_INSTRUCTION,
        tools=[toolset] if toolset else [],
        output_key="care_result",
    )


class CareAgentAdapter:
    """
    Tries ADK LlmAgent; falls back to deterministic CareAgent.
    The orchestrator calls: adapter.build_plan(plants, location)
    """

    def __init__(self, mcp_server=None, toolset=None):
        self._mcp = mcp_server
        self._toolset = toolset
        self._adk_agent = create_care_agent(toolset)
        self._heuristic = _HeuristicCareAgent(mcp_server) if mcp_server else None
        self.trace: list = []

    def build_plan(self, plants: list[str], location: str = "") -> dict[str, Any]:
        if self._adk_agent is not None:
            try:
                return self._run_adk(plants, location)
            except Exception as exc:
                logger.warning("ADK CareAgent failed (%s); using heuristic.", exc)

        if self._heuristic is not None:
            result = self._heuristic.build_plan(plants, location=location)
            self.trace = result.get("trace", [])
            return result

        raise RuntimeError("CareAgent has no mcp_server.")

    def _run_adk(self, plants: list[str], location: str) -> dict[str, Any]:
        from google.adk.runners import Runner
        from google.adk.sessions import InMemorySessionService
        from google.genai import types as genai_types

        session_service = InMemorySessionService()
        runner = Runner(
            agent=self._adk_agent,
            app_name="gardenai_care",
            session_service=session_service,
        )
        session_service.create_session(
            app_name="gardenai_care", user_id="local", session_id="care_session"
        )

        prompt = json.dumps({"plants": plants, "location": location or "unknown"})
        message = genai_types.Content(
            role="user",
            parts=[genai_types.Part(text=prompt)],
        )

        raw_output = ""
        for event in runner.run(
            user_id="local", session_id="care_session", new_message=message
        ):
            if event.is_final_response() and event.content:
                for part in event.content.parts:
                    if hasattr(part, "text"):
                        raw_output += part.text

        clean = raw_output.strip().lstrip("```json").rstrip("```").strip()
        parsed = json.loads(clean)

        # Convert ISO date strings back to date objects (Streamlit calendar page needs them)
        today = date.today()
        upcoming = []
        for t in parsed.get("upcoming_tasks", []):
            try:
                d = date.fromisoformat(t["date"])
            except (KeyError, ValueError):
                d = today
            upcoming.append({**t, "date": d})

        return {
            "weather": parsed.get("weather", {}),
            "schedule": parsed.get("schedule", []),
            "upcoming_tasks": upcoming,
            "trace": [],
        }
