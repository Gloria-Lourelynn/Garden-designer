# 🌿 GardenAI — AI-Powered Garden Planner

> **Google/Kaggle 5-Day AI Agents Capstone Project**
> A multi-agent garden design system built with Google ADK, real MCP server, and a
> layered security architecture — running entirely on your machine.

---

## 🌱 Problem

Most people struggle to design a garden suited to their specific conditions:
- Which plants thrive in their light level?
- How do companion-planting rules affect layout?
- What care schedule fits their plant mix?
- How does today's weather change what they should do?

Doing this well requires cross-domain reasoning across plant biology, spatial layout,
scheduling, and local conditions — a perfect task for a multi-agent AI system.

---

## 💡 Solution

GardenAI is a **multi-agent AI garden designer** that:
1. Takes a brief garden description ("a sunny herb patch with some tomatoes")
2. Routes it through a security layer (prompt-injection detection)
3. Coordinates three specialist AI agents (Plant → Layout → Care)
4. Each agent calls tools on a real MCP server
5. Returns a visual bed layout, plant recommendations, and 14-day care schedule
6. Renders everything in a beautiful, local Streamlit UI

---

## 🏗️ Architecture

```
User
 │
 ▼
┌────────────────────────────────────────────────────────────┐
│  Security Layer  (gardenai/security_layer.py)              │
│  • Prompt-injection detection (15+ regex patterns)         │
│  • Jailbreak pattern blocklist                             │
│  • Shell/SQL injection prevention via tool argument guard  │
│  • Length ceiling + empty-input rejection                  │
│  • MCP response validation (output integrity)              │
└───────────────────────┬────────────────────────────────────┘
                        │
                        ▼
┌────────────────────────────────────────────────────────────┐
│  Garden Orchestrator Agent  (agents/garden_agent.py)       │
│  Google ADK LlmAgent — coordinates sub-agents              │
│  Falls back to deterministic heuristic pipeline            │
│  when no API key is present                                │
└───────┬───────────────┬──────────────────┬─────────────────┘
        │               │                  │
        ▼               ▼                  ▼
┌───────────┐   ┌───────────────┐   ┌─────────────┐
│  Plant    │   │    Layout     │   │    Care     │
│  Agent    │   │    Agent      │   │    Agent    │
│           │   │               │   │             │
│ • Detects │   │ • Companion   │   │ • Weather   │
│   garden  │   │   planting    │   │   advice    │
│   style   │   │   checks      │   │ • Watering  │
│ • Selects │   │ • Grid layout │   │   schedule  │
│   plants  │   │   placement   │   │ • Fertilize │
│ • Scores  │   │               │   │ • Pruning   │
│   matches │   │               │   │   calendar  │
└─────┬─────┘   └──────┬────────┘   └──────┬──────┘
      │                │                   │
      └────────────────┴───────────────────┘
                        │
                        ▼
┌────────────────────────────────────────────────────────────┐
│  MCP Server  (mcp/garden_server.py)                        │
│  Real MCP protocol — FastMCP over stdio transport          │
│                                                            │
│  Plant Database Tools:                                     │
│    • get_plant_info(plant)                                 │
│    • check_plant_compatibility(plant_a, plant_b)           │
│                                                            │
│  Garden Calculator Tools:                                  │
│    • calculate_sunlight_needs(plants, site_condition)      │
│    • generate_garden_layout(plants, grid_cols, grid_rows)  │
│                                                            │
│  Care & Schedule Tools:                                    │
│    • get_care_schedule(plants)                             │
│                                                            │
│  Weather Tools:                                            │
│    • get_weather_requirements(location)                    │
└───────────────────────┬────────────────────────────────────┘
                        │
                        ▼
┌────────────────────────────────────────────────────────────┐
│  Streamlit UI  (app.py + pages/)                           │
│  • Landing / onboarding wizard                             │
│  • Dashboard with live stats                               │
│  • Plant recommendations with match scores                 │
│  • Visual garden bed (SVG)                                 │
│  • Care plan + 14-day calendar                             │
│  • Custom plant builder                                    │
│  • Settings / Journal / Agent trace viewer                 │
└────────────────────────────────────────────────────────────┘
```

---

## 🤖 ADK Agent System (Task 1)

The project implements a **Google ADK multi-agent topology**:

| Agent | File | Responsibility |
|-------|------|----------------|
| Orchestrator | `agents/garden_agent.py` | Root coordinator; delegates to sub-agents |
| Plant Agent | `agents/plant_agent.py` | Detects garden style; selects & scores plants |
| Layout Agent | `agents/layout_agent.py` | Companion checks; 2D grid placement |
| Care Agent | `agents/care_agent.py` | Weather + watering/fertilizing/pruning schedule |

Each agent:
- Is a `google.adk.agents.LlmAgent` using `gemini-2.0-flash` via LiteLLM
- Has access to the MCP toolset (tools forwarded from `mcp/garden_server.py`)
- Has a graceful heuristic fallback when no API key is present
- Logs a reasoning trace (Thought → Action → Observation) visible in Settings

**Dual-mode design:** the app is fully functional with zero API keys (heuristic mode).
Add `GOOGLE_API_KEY` to unlock the LLM reasoning path.

---

## 🔌 Real MCP Server (Task 2)

`mcp/garden_server.py` is a **genuine MCP server** using the official `mcp` SDK
(`FastMCP`), running over stdio transport — not a simulation.

```bash
# Run the MCP server standalone to test it
python mcp/garden_server.py
```

The ADK orchestrator spawns it as a subprocess via `MCPToolset(StdioServerParameters(...))`.
All garden tools are exposed as proper MCP tools with JSON schemas discoverable via
`tools/list`.

The legacy `gardenai/mcp_server.py` is kept as the in-process fallback so the app
works without the `mcp` package installed.

---

## 🔒 Security Architecture (Task 3)

All security logic lives in `gardenai/security_layer.py` with full documentation
of each attack prevented:

### Attacks prevented and how

| Attack | Detection | Where |
|--------|-----------|-------|
| Prompt injection | 31 regex patterns (`ignore previous instructions`, `disregard system prompt`, etc.) | `check_request_text()` |
| Jailbreak (`DAN`, `act as`, `you are now`) | Pattern blocklist | `check_request_text()` |
| Role-switching (`pretend to be`, `roleplay as`) | Pattern blocklist | `check_request_text()` |
| Shell injection via tool args (`rm -rf`, `; bash`) | Allowlist regex on plant names | `sanitise_plant_name()` |
| SQL injection (`DROP TABLE`, `UNION SELECT`) | Pattern blocklist | `check_request_text()` |
| Code injection (`exec(`, `eval(`, `os.system`) | Pattern blocklist | `check_request_text()` |
| Resource exhaustion (free text) | 600-char input ceiling | `check_request_text()` |
| Resource exhaustion (layout requests) | 400-cell grid limit; 40-plant limit | `validate_layout_request()` |
| Malformed MCP responses | Key presence + payload size check | `validate_mcp_response()` |
| Secret leakage to MCP subprocess | Minimal child-process environment (`PATH`/`PYTHONPATH`/`HOME` only — no inherited API keys) | `garden_agent.py` (`_build_mcp_toolset()`) |

### Security pipeline

There are two related but distinct entry points, not one single linear chain:

**1. Free-text "vibe" input** (e.g. "a sunny herb patch with tomatoes"), handled in `actions.py`:

```
User text → check_request_text() → [blocked if flagged / empty / too long]
                ↓ (passed)
           ADK Agent or heuristic pipeline
                ↓
           sanitise_plant_name() inside MCP server (per plant argument)
                ↓
           MCP Tool execution
                ↓
           validate_mcp_response() before UI render
```

**2. Explicit layout requests** (grid size + plant list), handled separately wherever a layout
is built (e.g. Garden Design page, Layout Agent):

```
Plant list + grid size → validate_layout_request() → [blocked if oversized]
                ↓ (passed)
           generate_garden_layout() MCP tool
                ↓
           validate_mcp_response() before UI render
```

`check_request_text()` and `validate_layout_request()` guard different inputs (free text vs.
structured layout parameters) and are called from different places in the codebase — they are
not steps in a single shared pipeline.

---

## 🚀 How to Run Locally

### 1. Clone and install

```bash
git clone <your-repo-url>
cd gardenai

# Install core dependencies
pip install streamlit pandas mcp

# Optional: ADK + LiteLLM for Gemini agent mode
pip install google-adk litellm
```

### 2. Configure environment (optional)

```bash
cp .env.example .env
# Edit .env and add your Gemini API key if you have one
# The app works fully without one
```

### 3. Load environment variables

```bash
# If you installed python-dotenv:
pip install python-dotenv

# Or export manually:
export GOOGLE_API_KEY=your_key_here
```

### 4. Run

```bash
streamlit run app.py
```

Open http://localhost:8501 in your browser.

---

## 📁 Project Structure

```
gardenai/
├── app.py                          # Streamlit entry point + onboarding
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template (no real keys)
├── .gitignore                      # Protects .env and other secrets
│
├── agents/                         # ADK multi-agent system (NEW)
│   ├── __init__.py
│   ├── garden_agent.py             # Root GardenOrchestratorAgent (ADK LlmAgent)
│   ├── plant_agent.py              # PlantAgentAdapter (ADK + heuristic fallback)
│   ├── layout_agent.py             # LayoutAgentAdapter (ADK + heuristic fallback)
│   └── care_agent.py               # CareAgentAdapter (ADK + heuristic fallback)
│
├── mcp/                            # Real MCP server (NEW)
│   ├── __init__.py
│   └── garden_server.py            # FastMCP server over stdio — real MCP protocol
│
├── gardenai/                       # Core library (preserved + enhanced)
│   ├── __init__.py
│   ├── config.py                   # Plant database, CSS, garden themes (unchanged)
│   ├── security_layer.py           # Security & validation layer (NEW — extracted)
│   ├── agents.py                   # Heuristic agents + re-exports from security_layer
│   ├── mcp_server.py               # In-process MCP simulation (fallback, unchanged)
│   ├── state.py                    # Session state — now wires GardenOrchestratorAgent
│   ├── actions.py                  # Cross-page actions — now uses security_layer
│   ├── render.py                   # SVG garden bed renderer (unchanged)
│   └── weather.py                  # Local mock weather (unchanged)
│
└── pages/                          # Streamlit pages (UI unchanged, backend upgraded)
    ├── 1_Dashboard.py              # + ADK mode badge
    ├── 2_Plant_Recommendations.py
    ├── 3_Garden_Design.py
    ├── 4_Care_Plan.py
    ├── 5_Calendar.py
    └── 6_Settings.py               # + ADK status + enhanced security explanation
```

---

## 🔑 API Key Setup

**The app works with zero API keys.** The heuristic pipeline runs entirely locally.

To enable ADK + Gemini multi-agent mode:

1. Get a free API key at https://aistudio.google.com/app/apikey
2. Copy `.env.example` → `.env`
3. Set `GOOGLE_API_KEY=your_key_here` in `.env`
4. Install ADK: `pip install google-adk litellm`
5. Restart the app

The Dashboard will show a green **"ADK + Gemini active"** badge when the key is detected.

**Security guarantee:** the `.env` file is in `.gitignore` and will never be committed.
The `.env.example` file contains only placeholder text — no real credentials.

---

## 🌿 Features

- **AI plant recommendations** — matched to your light level, space, and goals
- **Companion planting checks** — conflicts flagged before layout is built
- **Visual SVG garden bed** — responsive grid with emoji plants
- **14-day care calendar** — watering, fertilizing, pruning schedule
- **Weather-informed advice** — local conditions factor into care plan
- **Custom plant builder** — pick your own plants and score the result
- **Garden journal** — history of past plans with context compression
- **Multi-agent trace viewer** — step-through Thought → Action → Observation trail
- **Security sandbox** — test the guardrail live in Settings → "How it thinks"

---

## 📋 Capstone Rubric Coverage

| Requirement | Implementation |
|-------------|----------------|
| Multi-agent system | `GardenOrchestratorAgent` → `PlantAgent` + `LayoutAgent` + `CareAgent` |
| Google ADK | `LlmAgent`, `MCPToolset`, `StdioServerParameters`, `Runner`, `InMemorySessionService` |
| MCP Server | `mcp/garden_server.py` using `FastMCP` + stdio transport (not a simulation) |
| Agent-to-agent communication | Orchestrator delegates to sub-agents; results flow back up |
| Tool use | 6 MCP tools across 4 tool groups |
| Security | `security_layer.py` — injection detection, output validation, argument sanitisation, sandboxed MCP subprocess (no inherited secrets) |
| Local-first | Zero network calls; works offline; only optional Gemini dependency |
| No secrets in code | `.env.example` template; `.gitignore` protects `.env` |
| Observability | Full reasoning trace in Settings → "How it thinks" |
