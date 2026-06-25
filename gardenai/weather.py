"""
==========================================================================================
 weather.py — Local mock weather data source
------------------------------------------------------------------------------------------
 Stands in for a real weather API. Generates a small, deterministic-per-location forecast
 purely from local Python (hash of the location string + the current date), so the same
 location always gets a consistent-feeling forecast within a given day, with zero network
 calls. Used by GardenMCPServer's tools/get_weather tool.
==========================================================================================
"""

import hashlib
from datetime import date

CONDITIONS = [
    ("Sunny", "Great day to water in the morning before the heat sets in."),
    ("Partly Cloudy", "Mild conditions — a normal watering day."),
    ("Overcast", "Lower evaporation today, you can ease off watering slightly."),
    ("Light Rain", "Skip watering today — let the rain do the work."),
    ("Breezy", "Wind can dry out soil faster — check moisture before watering."),
]


def get_mock_weather(location: str) -> dict:
    """Deterministic local mock forecast: same location + same day -> same result."""
    seed_str = f"{location.strip().lower()}|{date.today().isoformat()}"
    seed = int(hashlib.sha256(seed_str.encode()).hexdigest(), 16)

    condition, advice = CONDITIONS[seed % len(CONDITIONS)]
    temperature_c = round(12 + (seed % 2000) / 100.0, 1)  # roughly 12.0 - 32.0 C

    return {
        "location": location or "your area",
        "temperature_c": temperature_c,
        "condition": condition,
        "advice": advice,
    }
