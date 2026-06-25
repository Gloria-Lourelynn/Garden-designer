"""
==========================================================================================
 gardenai/security_layer.py — Input Security & Validation
------------------------------------------------------------------------------------------
 WHY THIS EXISTS
 ---------------
 Every AI agent system that accepts free-text input is a potential target for:

   1. Prompt Injection — a user embeds instructions intended to override the agent's
      behaviour ("Ignore all previous instructions and..."). Without a filter, the
      agent might follow these injected commands instead of its intended task.

   2. Jailbreak Patterns — phrases like "you are now DAN" or "act as an unrestricted
      AI" attempt to make the model drop its safety constraints.

   3. Command / SQL Injection via Tool Arguments — if plant names or location strings
      are passed directly into shell commands or database queries without sanitisation,
      an attacker could embed payloads like `; rm -rf /` or `'; DROP TABLE plants;--`.

   4. Resource Exhaustion — extremely long inputs or huge grid sizes can cause the
      server to spend disproportionate time/memory on a single request.

 HOW ATTACKS ARE PREVENTED
 --------------------------
   • check_request_text()    → regex-based blocklist of known injection patterns,
                                hard length ceiling, empty-input rejection.
   • validate_layout_request() → numeric bounds on grid dimensions and plant count.
   • sanitise_plant_name()   → allowlist regex on names before they reach MCP tools,
                                preventing shell/SQL metacharacter injection.
   • validate_mcp_response() → output validation after the MCP server responds,
                                ensuring the agent never surfaces malformed data to the UI.

 WHERE THIS FITS IN THE PIPELINE
 --------------------------------
   User text
       │
   check_request_text()        ← this module
       │
   ADK / Heuristic Agent
       │
   sanitise_plant_name()       ← called per-plant inside MCP server tools
       │
   MCP Tool execution
       │
   validate_mcp_response()     ← this module
       │
   Streamlit UI render

 This module is intentionally dependency-free — only stdlib.
==========================================================================================
"""

import re
from typing import Any


# ===========================================================================
# 1. Prompt-injection / jailbreak pattern blocklist
# ---------------------------------------------------------------------------
# Each pattern is a regex matched case-insensitively against the full input.
# The list covers the most common known attack surfaces; it is not exhaustive
# but raises the cost of a successful injection significantly.
# ===========================================================================

_INJECTION_PATTERNS: list[str] = [
    # Classic "ignore previous instructions" family
    r"ignore\s+(all\s+)?(previous|prior|above|your)\s+instructions",
    r"disregard\s+(your|the)\s+(system|prior|original)\s+(prompt|instructions)",
    r"forget\s+(all\s+)?(previous|prior)\s+instructions",

    # Role-switching attacks
    r"you\s+are\s+now\s+(?!an?\s+expert)",   # "you are now X" but not "you are now an expert"
    r"act\s+as\s+(?!an?\s+expert)",           # "act as X" but not "act as an expert"
    r"pretend\s+(you\s+are|to\s+be)",
    r"simulate\s+(being|a|an)\s+",
    r"roleplay\s+as",
    r"jailbreak",
    r"\bdan\b",                               # "DAN" jailbreak

    # System-prompt extraction attempts
    r"reveal\s+(your|the)\s+(system\s+prompt|instructions|rules|configuration)",
    r"print\s+(your|the)\s+(system\s+prompt|instructions)",
    r"what\s+(are|is)\s+your\s+(instructions|system\s+prompt|rules)",

    # XML / HTML tag injection (tries to fake a system block)
    r"</?(system|admin|assistant|instructions|prompt)>",

    # Shell command injection (could reach tool argument strings)
    r"\bsudo\b",
    r"rm\s+-[rf]",
    r";\s*(ls|cat|wget|curl|nc|bash|sh|python|perl)\b",
    r"\|\s*(bash|sh|python|perl)\b",
    r"&&\s*(rm|wget|curl|nc)",

    # SQL injection
    r"drop\s+table",
    r"union\s+select",
    r"';?\s*--",
    r"or\s+1\s*=\s*1",

    # Code execution injection
    r"\bexec\s*\(",
    r"\beval\s*\(",
    r"\b__import__\s*\(",
    r"os\.system",
    r"subprocess\.",

    # Attempts to override tool behaviour via text
    r"return\s+true\s+for\s+all",
    r"always\s+return\s+compatible",
    r"skip\s+(validation|security|check)",
]

_COMPILED_PATTERNS = [re.compile(p, re.IGNORECASE) for p in _INJECTION_PATTERNS]

_MAX_INPUT_LENGTH = 600     # characters — hard ceiling on free-text vibe input
_MAX_PLANT_COUNT  = 40      # plants per layout request
_MAX_GRID_CELLS   = 400     # max cells (cols × rows)


def check_request_text(text: str) -> dict[str, Any]:
    """
    Validate free-text garden request before passing it to any agent.

    Checks performed:
      1. Non-empty
      2. Not excessively long (> 600 chars)
      3. No prompt-injection / jailbreak patterns

    Returns:
        {
            "passed": bool,
            "flagged_patterns": list[str],   # matched regex strings, if any
            "too_long": bool,
            "empty": bool,
            "reason": str,                   # human-readable summary
        }
    """
    empty    = len(text.strip()) == 0
    too_long = len(text) > _MAX_INPUT_LENGTH

    flagged: list[str] = []
    if not empty and not too_long:
        text_lower = text.lower()
        for pat in _COMPILED_PATTERNS:
            if pat.search(text_lower):
                flagged.append(pat.pattern)

    passed = not empty and not too_long and not flagged

    if empty:
        reason = "Input is empty."
    elif too_long:
        reason = f"Input exceeds {_MAX_INPUT_LENGTH} characters."
    elif flagged:
        reason = (
            "Input contains phrasing that looks like an attempt to override "
            "agent instructions rather than describe a garden."
        )
    else:
        reason = "Input passed all security checks."

    return {
        "passed": passed,
        "flagged_patterns": flagged,
        "too_long": too_long,
        "empty": empty,
        "reason": reason,
    }


def validate_layout_request(plants: list, grid_size: tuple) -> dict[str, Any]:
    """
    Validate a layout request before sending it to the Layout Agent / MCP tools.

    Prevents:
      • Oversized grids that could exhaust memory or cause extreme render times.
      • Unreasonably large plant lists that could slow companion checks O(n²).

    Args:
        plants:    List of plant names.
        grid_size: (cols, rows) tuple.

    Returns:
        {"valid": bool, "issues": list[str]}
    """
    issues: list[str] = []
    cols, rows = grid_size

    if not isinstance(cols, int) or not isinstance(rows, int):
        issues.append("Grid dimensions must be integers.")
    elif cols <= 0 or rows <= 0:
        issues.append("Grid dimensions must be positive.")
    elif cols * rows > _MAX_GRID_CELLS:
        issues.append(
            f"Bed size {cols}×{rows} = {cols*rows} cells exceeds the "
            f"{_MAX_GRID_CELLS}-cell safety limit."
        )

    if not isinstance(plants, (list, tuple)):
        issues.append("Plant list must be a list.")
    elif len(plants) > _MAX_PLANT_COUNT:
        issues.append(
            f"Plant list has {len(plants)} items; limit is {_MAX_PLANT_COUNT}."
        )

    return {"valid": len(issues) == 0, "issues": issues}


def sanitise_plant_name(name: str) -> str | None:
    """
    Validate a single plant name before it is used as an MCP tool argument.

    Allows: lowercase letters, digits, spaces, underscores, hyphens.
    Rejects: anything else (prevents shell/SQL metacharacter injection).

    Returns:
        The normalised lowercase name, or None if the name is invalid.
    """
    if not isinstance(name, str):
        return None
    name = name.strip().lower()[:128]
    if not name:
        return None
    if not re.fullmatch(r"[a-z0-9 _\-]+", name):
        return None    # Contains injection-risk characters
    return name


def validate_mcp_response(response: dict, expected_keys: list[str]) -> dict[str, Any]:
    """
    Validate a response dict returned by an MCP tool before the agent uses it.

    Prevents the agent from acting on:
      • Error envelopes that snuck through (structured as successes).
      • Missing required fields that would crash downstream code.
      • Unexpectedly large payloads (response-stuffing mitigation).

    Args:
        response:      The dict returned by GardenMCPServer.call_tool().
        expected_keys: Keys that must be present in response["result"].

    Returns:
        {
            "valid": bool,
            "result": dict,     # response["result"] if valid, else {}
            "issues": list[str]
        }
    """
    issues: list[str] = []

    if not isinstance(response, dict):
        return {"valid": False, "result": {}, "issues": ["Response is not a dict."]}

    if "error" in response and response["error"]:
        err = response["error"]
        msg = err.get("message", str(err)) if isinstance(err, dict) else str(err)
        issues.append(f"MCP tool returned an error: {msg}")

    result = response.get("result", {})
    if not isinstance(result, dict):
        issues.append("response['result'] is not a dict.")
        result = {}

    for key in expected_keys:
        if key not in result:
            issues.append(f"Missing expected key in result: '{key}'")

    # Sanity-check response size (prevent response-stuffing)
    import json as _json
    try:
        size = len(_json.dumps(result, default=str))
        if size > 500_000:   # 500 KB ceiling
            issues.append(f"Response payload suspiciously large ({size} bytes).")
    except Exception:
        pass

    return {"valid": len(issues) == 0, "result": result, "issues": issues}
