"""
==========================================================================================
 mcp_server.py — Local Model Context Protocol (MCP) server simulation
------------------------------------------------------------------------------------------
 GardenMCPServer is a local, in-process stand-in for a Model Context Protocol server.
 It exposes a `tools/list`-style discovery schema and responds to `tools/call`-style
 requests with structured JSON — the same shape a real MCP server would use over
 stdio/SSE, just without the transport layer. Every agent in agents.py routes its tool
 calls through a single shared GardenMCPServer instance.

 Tool groups (mirroring the "Plant Database / Garden Calculator / Weather & Advice"
 tool groups from the architecture diagram):

   Plant Database Tool:
     tools/check_companion_status
     tools/get_plant_info

   Garden Calculator Tool:
     tools/calculate_sunlight_needs
     tools/render_visual_grid

   Weather & Advice Tool:
     tools/get_weather

 All tool logic reads from local static mock data (config.py, weather.py) — no external
 API calls.
==========================================================================================
"""

import time
from datetime import datetime

from gardenai.config import PLANT_DATABASE, COMPANION_RULES
from gardenai.weather import get_mock_weather


class GardenMCPServer:
    """
    Local MCP server. Each tool has a JSON-schema-like input/output schema (for
    discovery via list_tools) and a handler method for the actual local computation.
    call_tool() is the single entrypoint agents use, returning an MCP-shaped response.
    """

    SERVER_NAME = "garden-mcp-server"
    SERVER_VERSION = "1.0.0-local"

    def __init__(self):
        self.call_count = 0
        # Operational safety limits
        self.MAX_CELLS = 400
        self.MAX_PLANTS = 100
        self.MAX_EXECUTION_MS = 5000
        self.tool_registry = {
            "tools/check_companion_status": {
                "group": "Plant Database Tool",
                "description": "Checks companion-planting compatibility between two plants.",
                "input_schema": {"plant_a": "string", "plant_b": "string"},
                "output_schema": {"compatible": "bool", "relationship": "string", "note": "string"},
                "handler": self._tool_check_companion_status,
            },
            "tools/get_plant_info": {
                "group": "Plant Database Tool",
                "description": "Looks up full plant info: sunlight needs, water, soil pH, season, care cadence.",
                "input_schema": {"plant": "string"},
                "output_schema": {"found": "bool", "info": "dict"},
                "handler": self._tool_get_plant_info,
            },
            "tools/calculate_sunlight_needs": {
                "group": "Garden Calculator Tool",
                "description": "Calculates aggregate sunlight requirements for a plant list given a site condition.",
                "input_schema": {"plants": "list[string]", "site_condition": "string | list[string]"},
                "output_schema": {"matches": "list", "mismatches": "list", "fit_score": "float"},
                "handler": self._tool_calculate_sunlight_needs,
            },
            "tools/render_visual_grid": {
                "group": "Garden Calculator Tool",
                "description": "Lays out a list of plants onto a 2D garden grid based on spacing needs.",
                "input_schema": {"plants": "list[string]", "grid_size": "tuple[int,int]"},
                "output_schema": {"grid": "list[list[dict]]", "utilization_pct": "float"},
                "handler": self._tool_render_visual_grid,
            },
            "tools/get_weather": {
                "group": "Weather & Advice Tool",
                "description": "Returns a short local mock weather forecast and a planting/watering note for a location.",
                "input_schema": {"location": "string"},
                "output_schema": {"temperature_c": "float", "condition": "string", "advice": "string"},
                "handler": self._tool_get_weather,
            },
        }

    # ---- MCP discovery endpoint (mirrors `tools/list`) ----------------------------------
    def list_tools(self) -> dict:
        return {
            "server": self.SERVER_NAME,
            "version": self.SERVER_VERSION,
            "tools": [
                {"name": name, "group": meta["group"], "description": meta["description"],
                 "input_schema": meta["input_schema"], "output_schema": meta["output_schema"]}
                for name, meta in self.tool_registry.items()
            ],
        }

    # ---- MCP call endpoint (mirrors `tools/call`) ----------------------------------------
    def call_tool(self, tool_name: str, arguments: dict) -> dict:
        """Executes a tool call and returns an MCP-shaped JSON response envelope."""
        self.call_count += 1
        request_id = f"req_{self.call_count:04d}"
        timestamp = datetime.now().isoformat(timespec="milliseconds")
        start = time.perf_counter()

        if tool_name not in self.tool_registry:
            return {
                "jsonrpc": "2.0", "id": request_id, "timestamp": timestamp,
                "error": {"code": -32601, "message": f"Tool not found: {tool_name}"},
            }

        # Validate arguments against the declared input schema
        schema = self.tool_registry[tool_name].get("input_schema", {})
        valid, issues = self._validate_arguments(schema, arguments)
        if not valid:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 3)
            return {
                "jsonrpc": "2.0", "id": request_id, "timestamp": timestamp,
                "tool": tool_name,
                "error": {"code": -32002, "message": "Invalid arguments", "details": issues},
                "meta": {"execution_time_ms": elapsed_ms, "server": self.SERVER_NAME},
            }

        try:
            handler = self.tool_registry[tool_name]["handler"]
            # Run the handler and enforce a soft execution-time ceiling
            result = handler(**arguments)
            elapsed_ms = round((time.perf_counter() - start) * 1000, 3)
            # If the handler took too long, return an execution-time warning
            if elapsed_ms > self.MAX_EXECUTION_MS:
                return {
                    "jsonrpc": "2.0", "id": request_id, "timestamp": timestamp,
                    "tool": tool_name,
                    "error": {"code": -32003, "message": "Handler execution time exceeded limit", "meta": {"execution_time_ms": elapsed_ms}},
                    "meta": {"execution_time_ms": elapsed_ms, "server": self.SERVER_NAME},
                }
            return {
                "jsonrpc": "2.0", "id": request_id, "timestamp": timestamp,
                "tool": tool_name, "result": result,
                "meta": {"execution_time_ms": elapsed_ms, "server": self.SERVER_NAME},
            }
        except Exception as exc:  # never let a bad tool call crash the app
            elapsed_ms = round((time.perf_counter() - start) * 1000, 3)
            return {
                "jsonrpc": "2.0", "id": request_id, "timestamp": timestamp,
                "tool": tool_name, "error": {"code": -32000, "message": str(exc)},
                "meta": {"execution_time_ms": elapsed_ms, "server": self.SERVER_NAME},
            }

    def _validate_arguments(self, schema: dict, arguments: dict) -> tuple:
        """Simple schema-based argument validation.

        schema: mapping of arg -> type description (simple strings like 'string',
                'list[string]', 'tuple[int,int]').
        Returns (valid: bool, issues: list[str]).
        """
        issues = []
        # Ensure arguments is a dict
        if not isinstance(arguments, dict):
            return False, ["Arguments must be a mapping/dict"]

        def matches_expected(exp: str, val) -> bool:
            e = str(exp).strip().lower()
            # Union types
            if "|" in e:
                for part in [p.strip() for p in e.split("|")]:
                    if matches_expected(part, val):
                        return True
                return False
            # List container
            if e.startswith("list[") or e == "list":
                return isinstance(val, (list, tuple))
            # Tuple container
            if e.startswith("tuple[") or e == "tuple":
                return isinstance(val, (list, tuple))
            if e == "string":
                return isinstance(val, str)
            if e == "int":
                return isinstance(val, int)
            if e == "float":
                return isinstance(val, (float, int))
            if e == "dict":
                return isinstance(val, dict)
            # fallback: unknown type -> accept
            return True

        for key, expected in schema.items():
            if key not in arguments:
                issues.append(f"Missing required argument: {key}")
                continue
            val = arguments[key]
            try:
                if not matches_expected(expected, val):
                    issues.append(f"{key} does not match expected type {expected}")
            except Exception:
                issues.append(f"Unable to validate argument: {key}")

        # Extra safety checks for common tool arguments
        if "grid_size" in arguments:
            gs = arguments.get("grid_size")
            if not isinstance(gs, (list, tuple)) or len(gs) != 2:
                issues.append("grid_size must be a 2-tuple/list of integers (cols, rows)")
            else:
                cols, rows = gs
                if not (isinstance(cols, int) and isinstance(rows, int)):
                    issues.append("grid_size values must be integers")
                elif cols <= 0 or rows <= 0:
                    issues.append("grid_size dimensions must be > 0")
                elif cols * rows > self.MAX_CELLS:
                    issues.append(f"grid_size too large: {cols}x{rows} exceeds max cells {self.MAX_CELLS}")

        if "plants" in arguments:
            plants = arguments.get("plants")
            if not isinstance(plants, (list, tuple)):
                issues.append("plants must be a list")
            else:
                if len(plants) > self.MAX_PLANTS:
                    issues.append(f"Too many plants: {len(plants)} (max {self.MAX_PLANTS})")

        return (len(issues) == 0), issues

    # ---- Plant Database Tool implementations -----------------------------------------------
    @staticmethod
    def _tool_check_companion_status(plant_a: str, plant_b: str) -> dict:
        a, b = plant_a.lower().strip(), plant_b.lower().strip()
        pair, pair_rev = (a, b), (b, a)
        if pair in COMPANION_RULES["good"] or pair_rev in COMPANION_RULES["good"]:
            return {"compatible": True, "relationship": "beneficial",
                    "note": f"{plant_a.title()} and {plant_b.title()} support each other (pest deterrence, nutrient sharing, or shade balance)."}
        if pair in COMPANION_RULES["bad"] or pair_rev in COMPANION_RULES["bad"]:
            return {"compatible": False, "relationship": "antagonistic",
                    "note": f"{plant_a.title()} and {plant_b.title()} compete for resources or inhibit growth — keep them apart."}
        return {"compatible": True, "relationship": "neutral",
                "note": f"No known strong interaction between {plant_a.title()} and {plant_b.title()}."}

    @staticmethod
    def _tool_get_plant_info(plant: str) -> dict:
        info = PLANT_DATABASE.get(plant.lower().strip())
        if not info:
            return {"found": False, "info": None}
        return {"found": True, "info": info}

    # ---- Garden Calculator Tool implementations ---------------------------------------------
    @staticmethod
    def _tool_calculate_sunlight_needs(plants: list, site_condition) -> dict:
        # site_condition may be a single string (e.g. "full_sun") or a list/tuple of
        # acceptable conditions — themes like "shady woodland" span more than one tier.
        if isinstance(site_condition, (list, tuple, set)):
            accepted = {str(s).lower().strip() for s in site_condition}
        else:
            accepted = {str(site_condition).lower().strip()}

        matches, mismatches = [], []
        for p in plants:
            info = PLANT_DATABASE.get(p.lower())
            if not info:
                continue
            if info["sun"] in accepted:
                matches.append(p)
            else:
                mismatches.append({"plant": p, "needs": info["sun"], "site_has": sorted(accepted)})
        total = len(matches) + len(mismatches)
        fit_score = round((len(matches) / total) * 100, 1) if total else 0.0
        return {"matches": matches, "mismatches": mismatches, "fit_score": fit_score}

    @staticmethod
    def _tool_render_visual_grid(plants: list, grid_size: tuple) -> dict:
        cols, rows = grid_size
        total_cells = cols * rows
        grid = [[None for _ in range(cols)] for _ in range(rows)]
        cell_idx = 0
        placed = []
        for p in plants:
            info = PLANT_DATABASE.get(p.lower(), {"space_sqft": 1, "emoji": "🌱"})
            cells_needed = max(1, min(info["space_sqft"], total_cells - cell_idx))
            for _ in range(cells_needed):
                if cell_idx >= total_cells:
                    break
                r, c = divmod(cell_idx, cols)
                grid[r][c] = {"plant": p, "emoji": info.get("emoji", "🌱")}
                cell_idx += 1
            if cells_needed > 0:
                placed.append(p)
        # Ensure the bed is reasonably filled — target at least 75% utilization.
        target_pct = 75.0
        import math
        required_cells = math.ceil((target_pct / 100.0) * total_cells) if total_cells else 0

        # If current placement is below target, tile additional single-cell instances
        # of candidate plants into remaining empty cells until the required count or full.
        if cell_idx < required_cells:
            # choose plants to tile: prefer high-yield then fallback to given order
            candidates = sorted(plants, key=lambda n: -PLANT_DATABASE.get(n, {}).get("yield_score", 0))
            if not candidates:
                candidates = list(PLANT_DATABASE.keys())
            cand_idx = 0
            while cell_idx < min(required_cells, total_cells):
                r, c = divmod(cell_idx, cols)
                # find next candidate that exists in DB, fall back to first
                p = candidates[cand_idx % len(candidates)]
                emoji = PLANT_DATABASE.get(p, {}).get("emoji", "🌱")
                grid[r][c] = {"plant": p, "emoji": emoji}
                placed.append(p)
                cand_idx += 1
                cell_idx += 1

        utilization_pct = round((cell_idx / total_cells) * 100, 1) if total_cells else 0.0
        return {"grid": grid, "utilization_pct": utilization_pct, "placed_plants": placed}

    # ---- Weather & Advice Tool implementation ------------------------------------------------
    @staticmethod
    def _tool_get_weather(location: str) -> dict:
        return get_mock_weather(location)
