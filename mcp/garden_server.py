"""
==========================================================================================
 mcp/garden_server.py — Real MCP server using the official `mcp` SDK (FastMCP)
------------------------------------------------------------------------------------------
 This replaces the in-process simulation in gardenai/mcp_server.py with a genuine
 MCP server that speaks the Model Context Protocol over stdio transport. Agents
 (or any MCP-compatible client) connect to it via subprocess / stdio, exactly as
 the MCP spec defines.

 Run standalone for testing:
     python mcp/garden_server.py

 In production the ADK agent layer starts it automatically via MCPToolset.

 Tool groups exposed:
   ┌─────────────────────────┬────────────────────────────────────────────┐
   │ Group                   │ Tools                                      │
   ├─────────────────────────┼────────────────────────────────────────────┤
   │ Plant Database          │ get_plant_info, check_plant_compatibility  │
   │ Garden Calculator       │ calculate_sunlight_needs, generate_layout  │
   │ Care & Schedule         │ get_care_schedule                          │
   │ Weather                 │ get_weather_requirements                   │
   └─────────────────────────┴────────────────────────────────────────────┘

 Security note: all inputs are validated inside each tool before any computation.
 The server never executes arbitrary code, reads files, or makes network calls —
 it is entirely self-contained and safe to run locally without any API key.
==========================================================================================
"""

import sys
import os
import math
import hashlib
from datetime import date, datetime, timedelta
from typing import Any

# ---------------------------------------------------------------------------
# Allow `python mcp/garden_server.py` from the project root
# ---------------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from mcp.server.fastmcp import FastMCP
except ImportError:
    raise SystemExit(
        "The 'mcp' package is not installed.\n"
        "Run:  pip install mcp\n"
        "Then retry."
    )

from gardenai.config import PLANT_DATABASE, COMPANION_RULES
from gardenai.weather import get_mock_weather

# ---------------------------------------------------------------------------
# Server instance
# ---------------------------------------------------------------------------
mcp = FastMCP(
    name="garden-mcp-server",
    description=(
        "GardenAI local MCP server — exposes plant database lookups, companion "
        "planting checks, sunlight calculation, layout generation, care scheduling, "
        "and weather advice as structured MCP tools."
    ),
)

# ===========================================================================
# SECURITY HELPERS
# ---------------------------------------------------------------------------
# All tool inputs pass through these guards before any work is done.
# This prevents oversized payloads, code injection via plant-name fields,
# and absurd grid dimensions from crashing the server.
# ===========================================================================

_MAX_PLANTS = 100
_MAX_CELLS  = 400
_SAFE_NAME  = r"^[a-zA-Z0-9 _\-]+$"

import re as _re

def _safe_name(value: str, field: str = "plant") -> str:
    """Reject names that don't look like plant names (alphanumeric + space/underscore/hyphen).
    This prevents prompt-injection text from reaching downstream logic via tool arguments."""
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string")
    value = value.strip()[:128]
    if not value:
        raise ValueError(f"{field} must not be empty")
    if not _re.fullmatch(r"[a-zA-Z0-9 _\-]+", value):
        raise ValueError(
            f"{field} contains invalid characters — only letters, digits, spaces, "
            "underscores, and hyphens are allowed"
        )
    return value.lower()


def _safe_plant_list(plants: list[str]) -> list[str]:
    """Validate and normalise a list of plant names."""
    if not isinstance(plants, list):
        raise ValueError("plants must be a list of strings")
    if len(plants) > _MAX_PLANTS:
        raise ValueError(f"Too many plants ({len(plants)}); limit is {_MAX_PLANTS}")
    return [_safe_name(p, "plant name") for p in plants]


def _safe_grid(cols: int, rows: int) -> tuple[int, int]:
    """Validate grid dimensions."""
    if not (isinstance(cols, int) and isinstance(rows, int)):
        raise ValueError("grid cols and rows must be integers")
    if cols <= 0 or rows <= 0:
        raise ValueError("grid dimensions must be positive")
    if cols * rows > _MAX_CELLS:
        raise ValueError(
            f"Grid {cols}×{rows} = {cols*rows} cells exceeds the {_MAX_CELLS}-cell limit"
        )
    return cols, rows


# ===========================================================================
# TOOL: get_plant_info
# ===========================================================================

@mcp.tool()
def get_plant_info(plant: str) -> dict[str, Any]:
    """
    Look up full plant information from the local database.

    Args:
        plant: Plant name (e.g. "tomato", "basil", "hosta").

    Returns a dict with keys:
        found (bool), info (dict or None).
        info contains: sun, water, space_sqft, season, category,
        yield_score, emoji, description, soil_ph, care_cadence.
    """
    # Security: validate name before lookup
    try:
        name = _safe_name(plant)
    except ValueError as e:
        return {"found": False, "info": None, "error": str(e)}

    info = PLANT_DATABASE.get(name)
    if not info:
        return {"found": False, "info": None}
    return {"found": True, "info": dict(info)}


# ===========================================================================
# TOOL: check_plant_compatibility
# ===========================================================================

@mcp.tool()
def check_plant_compatibility(plant_a: str, plant_b: str) -> dict[str, Any]:
    """
    Check companion-planting compatibility between two plants.

    Args:
        plant_a: First plant name.
        plant_b: Second plant name.

    Returns:
        compatible (bool), relationship ("beneficial" | "antagonistic" | "neutral"),
        note (str explaining the relationship).
    """
    try:
        a = _safe_name(plant_a, "plant_a")
        b = _safe_name(plant_b, "plant_b")
    except ValueError as e:
        return {"compatible": True, "relationship": "unknown", "note": str(e)}

    pair, pair_rev = (a, b), (b, a)

    if pair in COMPANION_RULES["good"] or pair_rev in COMPANION_RULES["good"]:
        return {
            "compatible": True,
            "relationship": "beneficial",
            "note": (
                f"{plant_a.title()} and {plant_b.title()} support each other "
                "(pest deterrence, nutrient sharing, or shade balance)."
            ),
        }
    if pair in COMPANION_RULES["bad"] or pair_rev in COMPANION_RULES["bad"]:
        return {
            "compatible": False,
            "relationship": "antagonistic",
            "note": (
                f"{plant_a.title()} and {plant_b.title()} compete for resources "
                "or inhibit growth — keep them apart."
            ),
        }
    return {
        "compatible": True,
        "relationship": "neutral",
        "note": f"No known strong interaction between {plant_a.title()} and {plant_b.title()}.",
    }


# ===========================================================================
# TOOL: calculate_sunlight_needs
# ===========================================================================

@mcp.tool()
def calculate_sunlight_needs(
    plants: list[str],
    site_condition: str | list[str],
) -> dict[str, Any]:
    """
    Calculate aggregate sunlight requirements for a plant list given a site condition.

    Args:
        plants: List of plant names to evaluate.
        site_condition: Accepted sunlight tier(s) for the site.
            One of: "full_sun", "partial_shade", "shade", "deep_shade"
            — or a list of accepted tiers (e.g. ["partial_shade", "full_sun"]).

    Returns:
        matches (list): Plants that fit the site light.
        mismatches (list): Plants that don't fit, with their actual light need.
        fit_score (float): Percentage of plants that match (0–100).
    """
    try:
        plants = _safe_plant_list(plants)
    except ValueError as e:
        return {"matches": [], "mismatches": [], "fit_score": 0.0, "error": str(e)}

    if isinstance(site_condition, (list, tuple)):
        accepted = {str(s).lower().strip() for s in site_condition}
    else:
        accepted = {str(site_condition).lower().strip()}

    matches, mismatches = [], []
    for p in plants:
        info = PLANT_DATABASE.get(p)
        if not info:
            continue
        if info["sun"] in accepted:
            matches.append(p)
        else:
            mismatches.append({
                "plant": p,
                "needs": info["sun"],
                "site_has": sorted(accepted),
            })

    total = len(matches) + len(mismatches)
    fit_score = round((len(matches) / total) * 100, 1) if total else 0.0
    return {"matches": matches, "mismatches": mismatches, "fit_score": fit_score}


# ===========================================================================
# TOOL: generate_garden_layout
# ===========================================================================

@mcp.tool()
def generate_garden_layout(
    plants: list[str],
    grid_cols: int,
    grid_rows: int,
) -> dict[str, Any]:
    """
    Lay out a list of plants onto a 2-D garden grid, respecting spacing needs.

    Args:
        plants: Ordered list of plant names to place.
        grid_cols: Number of grid columns (width of the bed).
        grid_rows: Number of grid rows (depth of the bed).

    Returns:
        grid (list[list[dict|None]]): 2-D array of placed plants with emoji.
        utilization_pct (float): Percentage of cells filled.
        placed_plants (list[str]): Plants that were successfully placed.
    """
    try:
        plants   = _safe_plant_list(plants)
        cols, rows = _safe_grid(grid_cols, grid_rows)
    except ValueError as e:
        return {"grid": [], "utilization_pct": 0.0, "placed_plants": [], "error": str(e)}

    total_cells = cols * rows
    grid = [[None for _ in range(cols)] for _ in range(rows)]
    cell_idx = 0
    placed = []

    for p in plants:
        info = PLANT_DATABASE.get(p, {"space_sqft": 1, "emoji": "🌱"})
        cells_needed = max(1, min(info.get("space_sqft", 1), total_cells - cell_idx))
        for _ in range(cells_needed):
            if cell_idx >= total_cells:
                break
            r, c = divmod(cell_idx, cols)
            grid[r][c] = {"plant": p, "emoji": info.get("emoji", "🌱")}
            cell_idx += 1
        if cells_needed > 0:
            placed.append(p)

    # Pad to ≥75% utilisation with highest-yield plants
    target = math.ceil(0.75 * total_cells)
    if cell_idx < target:
        candidates = sorted(
            plants,
            key=lambda n: -PLANT_DATABASE.get(n, {}).get("yield_score", 0),
        ) or list(PLANT_DATABASE.keys())
        ci = 0
        while cell_idx < min(target, total_cells):
            r, c = divmod(cell_idx, cols)
            p = candidates[ci % len(candidates)]
            grid[r][c] = {
                "plant": p,
                "emoji": PLANT_DATABASE.get(p, {}).get("emoji", "🌱"),
            }
            placed.append(p)
            ci += 1
            cell_idx += 1

    utilization_pct = round((cell_idx / total_cells) * 100, 1) if total_cells else 0.0
    return {"grid": grid, "utilization_pct": utilization_pct, "placed_plants": placed}


# ===========================================================================
# TOOL: get_care_schedule
# ===========================================================================

@mcp.tool()
def get_care_schedule(plants: list[str]) -> dict[str, Any]:
    """
    Build a watering / fertilizing / pruning schedule for a plant list.

    Args:
        plants: List of plant names already placed in the garden.

    Returns:
        schedule (list[dict]): One entry per plant with watering_days,
            fertilize_weeks, prune (bool), emoji.
        upcoming_tasks (list[dict]): Flattened task list for the next 14 days,
            sorted by date.
    """
    try:
        plants = _safe_plant_list(plants)
    except ValueError as e:
        return {"schedule": [], "upcoming_tasks": [], "error": str(e)}

    # Water-need → cadence mapping (days between watering)
    WATER_CADENCE = {"low": 7, "medium": 3, "high": 1}
    # Fertilise every N weeks by category
    FERTILIZE_WEEKS = {
        "vegetable": 2, "fruit": 3, "herb": 4,
        "flower": 3, "tree": 6, "shrub": 6,
        "groundcover": 8, "fern": 8, "other": 4,
    }

    schedule = []
    for p in plants:
        info = PLANT_DATABASE.get(p, {})
        water_key = info.get("water", "medium")
        cat       = info.get("category", "other")
        schedule.append({
            "plant":           p,
            "emoji":           info.get("emoji", "🌱"),
            "watering_days":   WATER_CADENCE.get(water_key, 3),
            "fertilize_weeks": FERTILIZE_WEEKS.get(cat, 4),
            "prune":           info.get("prune", False),
        })

    # Build a 14-day task calendar
    today = datetime.now().date()
    tasks: list[dict] = []
    for entry in schedule:
        for offset in range(0, 14, max(1, entry["watering_days"])):
            tasks.append({
                "date":  (today + timedelta(days=offset)).isoformat(),
                "task":  f"Water {entry['plant'].title()}",
                "type":  "watering",
                "emoji": entry["emoji"],
            })
        fert_days = entry["fertilize_weeks"] * 7
        if fert_days <= 14:
            tasks.append({
                "date":  (today + timedelta(days=fert_days)).isoformat(),
                "task":  f"Fertilize {entry['plant'].title()}",
                "type":  "fertilizing",
                "emoji": entry["emoji"],
            })
        if entry["prune"]:
            tasks.append({
                "date":  (today + timedelta(days=7)).isoformat(),
                "task":  f"Prune {entry['plant'].title()}",
                "type":  "pruning",
                "emoji": entry["emoji"],
            })

    tasks.sort(key=lambda t: t["date"])
    return {"schedule": schedule, "upcoming_tasks": tasks}


# ===========================================================================
# TOOL: get_weather_requirements
# ===========================================================================

@mcp.tool()
def get_weather_requirements(location: str) -> dict[str, Any]:
    """
    Return a local mock weather forecast and planting advice for a location.

    Args:
        location: Free-text location string (e.g. "London, UK").

    Returns:
        location (str), temperature_c (float), condition (str), advice (str).

    Note: This tool is entirely local — no network call is made. The forecast
    is deterministic per location+date so the same query always returns the
    same result within a given day.
    """
    # Security: strip and truncate location string; no regex needed (it's for hashing only)
    location = str(location).strip()[:200] or "unknown"
    return get_mock_weather(location)


# ===========================================================================
# Entry point — run as stdio MCP server
# ===========================================================================

if __name__ == "__main__":
    # stdio transport is the standard for local MCP servers; agents spawn this
    # process and communicate via stdin/stdout.
    mcp.run(transport="stdio")
