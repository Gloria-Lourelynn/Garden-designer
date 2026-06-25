"""
==========================================================================================
 agents.py — Multi-agent ADK system
------------------------------------------------------------------------------------------
 Implements the agent topology from the architecture diagram:

     OrchestratorAgent  — receives the user's onboarding request, breaks it into tasks,
                           and coordinates the specialist agents below, then synthesizes
                           their outputs into one final plan.
     PlantAgent          — selects suitable plants based on conditions/preferences/goals.
     LayoutAgent          — creates the garden grid layout and placement plan.
     CareAgent            — generates the watering/fertilizing/pruning schedule and pulls
                           a local weather note to inform care advice.

 Every agent calls tools on a single shared GardenMCPServer instance (passed in by the
 OrchestratorAgent) and logs each step as a ReasoningStep, so the full multi-agent trace
 can be replayed step-by-step in the UI's observability views.

 This module also owns:
   - Security guardrails (input scanning + tool-argument validation), run before the
     orchestrator does any work.
   - Quality scoring of the resulting plan.
   - Journal/context-memory compression (token estimate based).
==========================================================================================
"""

import json
import random
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd

from gardenai.config import PLANT_DATABASE, GARDEN_THEMES, DEFAULT_GRID_SIZE
from gardenai.mcp_server import GardenMCPServer

# ---------------------------------------------------------------------------
# Re-export security helpers from the dedicated security_layer module so that
# existing import sites (pages/*.py, app.py) continue to work unchanged.
# New code should import directly from gardenai.security_layer.
# ---------------------------------------------------------------------------
from gardenai.security_layer import (
    check_request_text,          # noqa: F401 – re-exported for back-compat
    validate_layout_request,     # noqa: F401 – re-exported for back-compat
    sanitise_plant_name,         # noqa: F401 – re-exported for back-compat
    validate_mcp_response,       # noqa: F401 – re-exported for back-compat
)


# ==========================================================================================
# REASONING TRACE
# ==========================================================================================

@dataclass
class ReasoningStep:
    """One step in an agent's Thought -> Action -> Observation reasoning trail."""
    step_id: str
    agent: str
    phase: str            # "thought" | "action" | "observation"
    content: str
    tool_call: Optional[dict] = None
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%H:%M:%S.%f")[:-3])


class _BaseAgent:
    """Shared logging behavior for every specialist agent."""

    def __init__(self, mcp: "GardenMCPServer", name: str):
        self.mcp = mcp
        self.name = name
        self.trace: list[ReasoningStep] = []

    def reset_trace(self):
        self.trace = []

    def _log(self, phase: str, content: str, tool_call: dict = None) -> ReasoningStep:
        step = ReasoningStep(step_id=str(uuid.uuid4())[:8], agent=self.name,
                              phase=phase, content=content, tool_call=tool_call)
        self.trace.append(step)
        return step

    def _call(self, tool_name: str, arguments: dict) -> dict:
        resp = self.mcp.call_tool(tool_name, arguments)
        # If the MCP server returned an error envelope, log it and provide
        # a sensible default `result` so downstream agent code doesn't crash
        if isinstance(resp, dict) and resp.get("error"):
            err = resp.get("error", {})
            self._log("observation", f"Tool {tool_name} error: {err.get('message', 'unknown')}")
            # Default results per tool to keep agents resilient
            defaults = {
                "tools/calculate_sunlight_needs": {"matches": [], "mismatches": [], "fit_score": 0.0},
                "tools/get_plant_info": {"found": False, "info": {}},
                "tools/render_visual_grid": {"grid": [], "utilization_pct": 0.0, "placed_plants": []},
                "tools/check_companion_status": {"compatible": True, "relationship": "neutral", "note": ""},
                "tools/get_weather": {"temperature_c": 20.0, "condition": "unknown", "advice": ""},
            }
            resp.setdefault("result", defaults.get(tool_name, {}))
        return resp


# ==========================================================================================
# PLANT AGENT — selects suitable plants based on conditions, preferences, goals
# ==========================================================================================

class PlantAgent(_BaseAgent):
    def __init__(self, mcp: "GardenMCPServer"):
        super().__init__(mcp, name="Plant Agent")

    def parse_intent(self, vibe_text: str) -> dict:
        text = vibe_text.lower()
        theme_scores = {key: sum(1 for kw in meta["keywords"] if kw in text)
                         for key, meta in GARDEN_THEMES.items()}
        best_theme = max(theme_scores, key=theme_scores.get)
        if theme_scores[best_theme] == 0:
            best_theme = "sunny_vegetable"

        preferred_sun = GARDEN_THEMES[best_theme]["preferred_sun"]
        candidates = [name for name, info in PLANT_DATABASE.items() if info["sun"] in preferred_sun]

        if any(w in text for w in ["yield", "productive", "harvest", "vegetable", "veggie"]):
            candidates = sorted(candidates, key=lambda n: -PLANT_DATABASE[n]["yield_score"])
        else:
            random.shuffle(candidates)

        selected = candidates[:6] if candidates else list(PLANT_DATABASE.keys())[:5]

        return {
            "raw_text": vibe_text,
            "theme_key": best_theme,
            "theme_label": GARDEN_THEMES[best_theme]["label"],
            "site_condition": preferred_sun,
            "site_condition_label": preferred_sun[0].replace("_", " "),
            "candidate_plants": selected,
        }

    def recommend(self, vibe_text: str) -> dict:
        """Selects and scores plant candidates, returning a recommendation list."""
        self.reset_trace()
        self._log("thought", f"Reading the request: \u201c{vibe_text}\u201d \u2014 working out the garden style and goals.")
        intent = self.parse_intent(vibe_text)
        self._log("observation",
                   f"This sounds like a {intent['theme_label'].lower()} "
                   f"(light: {', '.join(t.replace('_', ' ') for t in intent['site_condition'])}).")

        self._log("thought", "Checking which candidates actually suit the available light before recommending them.")
        resp = self._call("tools/calculate_sunlight_needs",
                           {"plants": intent["candidate_plants"], "site_condition": intent["site_condition"]})
        self._log("action", f"Checking sunlight fit for {len(intent['candidate_plants'])} candidate plants.", tool_call=resp)
        self._log("observation", f"{resp['result']['fit_score']}% of candidates suit the light here.")

        good_plants = resp["result"]["matches"] if resp["result"]["matches"] else intent["candidate_plants"][:5]

        recommendations = []
        for p in good_plants:
            info_resp = self._call("tools/get_plant_info", {"plant": p})
            info = info_resp["result"]["info"] or {}
            match_score = round(min(99, 70 + info.get("yield_score", 1) * 3), 0)
            recommendations.append({
                "plant": p,
                "match_score": int(match_score),
                "description": info.get("description", ""),
                "emoji": info.get("emoji", "🌱"),
            })
        recommendations.sort(key=lambda r: -r["match_score"])
        self._log("observation", f"Selected {len(recommendations)} recommended plants for this garden.")

        return {"intent": intent, "sunlight_result": resp["result"], "recommendations": recommendations,
                "candidate_plants": good_plants, "trace": self.trace}


# ==========================================================================================
# LAYOUT AGENT — creates the garden grid layout and placement plan
# ==========================================================================================

class LayoutAgent(_BaseAgent):
    def __init__(self, mcp: "GardenMCPServer"):
        super().__init__(mcp, name="Layout Agent")

    def design(self, candidate_plants: list, grid_size: tuple = DEFAULT_GRID_SIZE) -> dict:
        self.reset_trace()
        self._log("thought", "Checking companion compatibility across the shortlist before placing anything.")

        companion_results = []
        for i in range(len(candidate_plants)):
            for j in range(i + 1, len(candidate_plants)):
                a, b = candidate_plants[i], candidate_plants[j]
                resp_c = self._call("tools/check_companion_status", {"plant_a": a, "plant_b": b})
                companion_results.append(resp_c["result"])
                tag = "pairs well" if resp_c["result"]["compatible"] else "conflicts"
                self._log("action", f"Checking {a.title()} next to {b.title()} \u2014 {tag}.", tool_call=resp_c)

        bad_pairs = [r for r in companion_results if not r["compatible"]]
        final_plants = list(candidate_plants)
        for r in bad_pairs:
            note = r["note"]
            for p in candidate_plants:
                if p.title() in note and p in final_plants and len(final_plants) > 3:
                    other = [x for x in candidate_plants if x.title() in note and x != p]
                    if other:
                        drop = min([p, other[0]], key=lambda x: PLANT_DATABASE.get(x, {}).get("yield_score", 0))
                        if drop in final_plants:
                            final_plants.remove(drop)
                    break
        if bad_pairs:
            self._log("observation", f"Found {len(bad_pairs)} conflicting pair(s) \u2014 swapped out the lower-yield plant in each case.")
        else:
            self._log("observation", "No conflicts found \u2014 this group plays nicely together.")

        self._log("thought", "Compatibility's settled \u2014 laying these out on the bed now.")
        resp_g = self._call("tools/render_visual_grid", {"plants": final_plants, "grid_size": grid_size})
        self._log("action", f"Placing {len(final_plants)} plants on a {grid_size[0]}\u00d7{grid_size[1]} bed.", tool_call=resp_g)
        self._log("observation", f"Bed filled to {resp_g['result']['utilization_pct']}% of its space.")

        return {"companion_results": companion_results, "final_plants": final_plants,
                "grid_result": resp_g["result"], "trace": self.trace}


# ==========================================================================================
# CARE AGENT — watering schedule, fertilizing plan, pruning tips, weather-informed advice
# ==========================================================================================

class CareAgent(_BaseAgent):
    def __init__(self, mcp: "GardenMCPServer"):
        super().__init__(mcp, name="Care Agent")

    def build_plan(self, final_plants: list, location: str = "") -> dict:
        self.reset_trace()
        self._log("thought", "Pulling today's local weather to inform watering advice.")
        weather_resp = self._call("tools/get_weather", {"location": location})
        self._log("action", f"Checking weather for {location or 'your area'}.", tool_call=weather_resp)
        self._log("observation", f"{weather_resp['result']['condition']}, {weather_resp['result']['temperature_c']}\u00b0C \u2014 {weather_resp['result']['advice']}")

        self._log("thought", "Building a care schedule from each plant's watering and fertilizing cadence.")
        schedule = []
        for p in final_plants:
            info_resp = self._call("tools/get_plant_info", {"plant": p})
            info = info_resp["result"]["info"] or {}
            schedule.append({
                "plant": p,
                "emoji": info.get("emoji", "🌱"),
                "watering_days": info.get("watering_days", 3),
                "fertilize_weeks": info.get("fertilize_weeks", 4),
                "prune": info.get("prune", False),
            })
        self._log("observation", f"Care schedule ready for {len(schedule)} plants.")

        upcoming_tasks = self._build_upcoming_tasks(schedule)
        self._log("observation", f"Generated {len(upcoming_tasks)} upcoming task(s) for the next 7 days.")

        return {"weather": weather_resp["result"], "schedule": schedule,
                "upcoming_tasks": upcoming_tasks, "trace": self.trace}

    @staticmethod
    def _build_upcoming_tasks(schedule: list) -> list:
        """Projects each plant's next watering/fertilizing/pruning event over 14 days."""
        tasks = []
        today = datetime.now().date()
        for entry in schedule:
            for offset in range(0, 14, max(1, entry["watering_days"])):
                d = today + timedelta(days=offset)
                tasks.append({"date": d, "task": f"Water {entry['plant'].title()}", "type": "watering", "emoji": entry["emoji"]})
            fert_days = entry["fertilize_weeks"] * 7
            if fert_days <= 14:
                d = today + timedelta(days=fert_days)
                tasks.append({"date": d, "task": f"Fertilize {entry['plant'].title()}", "type": "fertilizing", "emoji": entry["emoji"]})
            if entry["prune"]:
                d = today + timedelta(days=7)
                tasks.append({"date": d, "task": f"Prune {entry['plant'].title()}", "type": "pruning", "emoji": entry["emoji"]})
        tasks.sort(key=lambda t: t["date"])
        return tasks


# ==========================================================================================
# ORCHESTRATOR AGENT — coordinates all agents, combines outputs, prepares final response
# ==========================================================================================

class OrchestratorAgent:
    """
    Top-level coordinator. Receives the user's request, routes it through PlantAgent ->
    LayoutAgent -> CareAgent in sequence (each calling shared MCP tools), and combines
    their outputs into one final plan. Mirrors the "Orchestrator Agent" box in the
    architecture diagram.
    """

    def __init__(self, mcp_server: "GardenMCPServer" = None):
        self.mcp = mcp_server or GardenMCPServer()
        self.plant_agent = PlantAgent(self.mcp)
        self.layout_agent = LayoutAgent(self.mcp)
        self.care_agent = CareAgent(self.mcp)
        self.combined_trace: list[ReasoningStep] = []

    def run_full_plan(self, vibe_text: str, grid_size: tuple = DEFAULT_GRID_SIZE, location: str = "") -> dict:
        """Runs the full Plant -> Layout -> Care pipeline and merges every agent's trace."""
        plant_result = self.plant_agent.recommend(vibe_text)
        layout_result = self.layout_agent.design(plant_result["candidate_plants"], grid_size=grid_size)
        care_result = self.care_agent.build_plan(layout_result["final_plants"], location=location)

        self.combined_trace = (
            plant_result["trace"] + layout_result["trace"] + care_result["trace"]
        )

        return {
            "intent": plant_result["intent"],
            "sunlight_result": plant_result["sunlight_result"],
            "recommendations": plant_result["recommendations"],
            "companion_results": layout_result["companion_results"],
            "final_plants": layout_result["final_plants"],
            "grid_result": layout_result["grid_result"],
            "weather": care_result["weather"],
            "schedule": care_result["schedule"],
            "upcoming_tasks": care_result["upcoming_tasks"],
            "trace": self.combined_trace,
        }


# ==========================================================================================
# SECURITY & VALIDATION
# ------------------------------------------------------------------------------------------
# Moved to gardenai/security_layer.py and re-exported at the top of this module.
# See security_layer.py for full documentation of each check and the attacks prevented.
# ==========================================================================================

MAX_REASONABLE_GRID_CELLS = 400
MAX_REASONABLE_PLANT_COUNT = 40


# ==========================================================================================
# QUALITY SCORING
# ==========================================================================================

def score_layout(result_bundle: dict) -> dict:
    """Scores a generated garden plan against a local checklist."""
    sunlight_fit = result_bundle["sunlight_result"]["fit_score"]
    companion = result_bundle["companion_results"]
    conflicts = sum(1 for c in companion if not c["compatible"])
    total_pairs = max(1, len(companion))
    companion_score = round(100 * (1 - (conflicts / total_pairs)), 1)
    space_utilization = result_bundle["grid_result"]["utilization_pct"]

    final_plants = result_bundle["final_plants"]
    perennial_count = sum(1 for p in final_plants if PLANT_DATABASE.get(p, {}).get("season") == "perennial")
    low_water_count = sum(1 for p in final_plants if PLANT_DATABASE.get(p, {}).get("water") == "low")
    sustainability_score = round(min(100, 50 + perennial_count * 10 + low_water_count * 8), 1)

    overall = round((sunlight_fit + companion_score + space_utilization + sustainability_score) / 4, 1)

    return {
        "sustainability_score": sustainability_score,
        "space_efficiency": space_utilization,
        "companion_optimization": companion_score,
        "sunlight_fit": sunlight_fit,
        "overall_score": overall,
    }


# ==========================================================================================
# CONTEXT MEMORY / JOURNAL COMPRESSION
# ==========================================================================================

def estimate_tokens(text: str) -> int:
    """Rough local token estimate (no external tokenizer): ~4 characters per token."""
    return max(1, len(text) // 4)


def summarize_journal(history: list, keep_full: int = 2) -> dict:
    """Compresses older journal entries into one-line summaries; recent stay verbatim."""
    if not history:
        return {"recent": [], "summarized": [], "raw_tokens": 0, "optimized_tokens": 0, "savings_pct": 0.0}

    recent = history[-keep_full:] if keep_full > 0 else []
    older = history[:-keep_full] if keep_full > 0 else history

    raw_tokens = estimate_tokens(json.dumps(history, default=str))

    summarized = []
    for sess in older:
        summarized.append(f"[{sess['timestamp']}] {sess['theme']} \u2014 "
                           f"{len(sess['final_plants'])} plants, score {sess['overall_score']}")

    optimized_tokens = estimate_tokens(json.dumps(recent, default=str)) + estimate_tokens("\n".join(summarized))
    savings_pct = round((1 - (optimized_tokens / raw_tokens)) * 100, 1) if raw_tokens else 0.0

    return {"recent": recent, "summarized": summarized, "raw_tokens": raw_tokens,
            "optimized_tokens": optimized_tokens, "savings_pct": max(0.0, savings_pct)}
