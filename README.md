# Agentic Fluid Dynamics Monitor

## 1. Problem Statement

Fluid dynamics simulations produce massive streams of spatial-temporal data — velocity fields, pressure distributions, and kinetic energy states evolving over thousands of timesteps. Detecting anomalous behavior in these systems is critical: an unchecked vortex cascade or pressure spike can indicate imminent system failure.

Traditional monitoring relies on static thresholds — if velocity exceeds a fixed value, trigger an alert. However, fluid systems are inherently chaotic. A single spike may be transient noise, while a gradual upward trend over several timesteps signals genuine instability. Static thresholds cannot distinguish between the two, leading to either false alarms or missed critical events.

The challenge is to build an autonomous monitoring agent that can **reason about temporal trends**, **predict impending critical states before they reach absolute thresholds**, and **make structured intervention decisions** with clear rationale.

## 2. Proposed Solution

We propose an **agentic monitoring system** powered by a local large language model (LLM) that continuously analyzes fluid dynamics data, maintains historical context, and outputs structured intervention decisions.

### Architecture

```
HDF5 Data --> sensor.py --> memory_buffer.py --> brain.py --> agent_loop.py --> results.json --> Dashboard
              (extract)     (sliding window)     (LLM)        (orchestrate)     (output)        (React)
```

The system follows a **Sense-Memory-Reason-Act** loop:

1. **Sense** (`sensor.py`): Ingests raw fluid data from HDF5 files and extracts macroscopic statistics — maximum velocity, mean kinetic energy, pressure variance, and quadrant-based spatial analysis.

2. **Remember** (`memory_buffer.py`): Maintains a sliding window of the last N timesteps as structured JSON context, giving the LLM temporal awareness.

3. **Reason** (`brain.py`): Sends the historical context to an LLM (Qwen 3.5 via LM Studio) with a structured Pydantic tool schema. The LLM returns a typed `AgentAction` containing reasoning, action type, target quadrant, and intervention value. Falls back to rule-based logic if the LLM is unavailable.

4. **Act** (`agent_loop.py`): Orchestrates the full pipeline, logs all decisions, and produces a `results.json` file containing the complete timeseries, all interventions with LLM reasoning, and system metadata.

5. **Visualize** (`dashboard/`): A static React report (Vite) that displays the system metrics chart and the full agent decision log with reasoning.

### Data Source

The simulation data comes from **The Well** (Polymathic AI, NeurIPS 2024) — a 15TB collection of physics simulation datasets. We use the **Rayleigh-Bénard Convection** dataset (Rayleigh number 10^6, Prandtl number 1), which models thermal convection between heated and cooled plates.

- Original grid: 512 x 128
- Channels: U (x-velocity), V (y-velocity), P (pressure)
- Timesteps: 50
- Downsampled to 64 x 16 for dashboard rendering

### LLM Integration

The system uses **Qwen 3.5 2B** running locally via LM Studio, connected through an OpenAI-compatible API. The LLM receives a system prompt defining normal and critical state thresholds, along with a rolling window of historical heuristics. It outputs structured JSON matching a Pydantic schema, guaranteeing parseable decisions.

Without an LLM configured, the system falls back to a rule-based decision engine that checks velocity thresholds, kinetic energy trends, and pressure variance — ensuring the system always produces valid output.

## 3. File Structure

```
Assignment/
├── README.md                  # This report
├── pyproject.toml             # Python project configuration and dependencies
├── .env.example               # Environment variable template (LLM config)
├── .gitignore                 # Git ignore rules
├── sensor.py                  # Data ingestion and heuristic extraction
├── memory_buffer.py           # Sliding window context manager
├── brain.py                   # LLM integration and Pydantic schema
├── agent_loop.py              # Main orchestrator and results generator
├── data/
│   └── fluid_data.hdf5        # Processed simulation data (50 timesteps)
├── dashboard/
│   ├── package.json           # Node.js dependencies
│   ├── vite.config.js         # Vite build configuration
│   ├── index.html             # HTML entry point
│   └── src/
│       ├── main.jsx           # React entry point
│       ├── App.jsx            # Main dashboard component (all-in-one)
│       └── index.css          # Global styles
└── .github/
    └── workflows/
        └── deploy.yml         # GitHub Pages deployment workflow
```

## 4. File Descriptions

### `sensor.py`

Extracts macroscopic statistics from a single timestep of fluid data. Given a 2D velocity and pressure field, it computes:

- **Max Velocity**: Peak magnitude of the velocity vector across the grid
- **Mean Kinetic Energy**: Average of 0.5 * (U^2 + V^2) over the domain
- **Pressure Variance**: Spatial variance of the pressure field (indicator of turbulence)
- **Quadrant Analysis**: Divides the grid into four quadrants (Q1-Q4) and identifies which quadrant contains the highest velocity — providing spatial awareness for targeted interventions

### `memory_buffer.py`

Implements a sliding window buffer using `collections.deque`. Stores the last N states (default 5) and serializes them to JSON for LLM context. This gives the agent temporal awareness — it can detect trends (velocity increasing over 5 steps) rather than reacting to single snapshots.

### `brain.py`

The core decision-making module. Defines:

- **`AgentAction`** (Pydantic model): Typed output schema with fields for reasoning, action type (monitor/reduce pressure/deploy damper/alert cooling), target quadrant, and intervention value (0.0-1.0)
- **System prompt**: Defines normal state (KE < 0.0002, pressure variance < 0.003) and critical state (velocity > 0.12) thresholds
- **`query_llm_with_tools()`**: Sends context to the LLM with structured tool calling. Falls back to `_rule_based_decision()` if no API key is configured or the LLM fails
- **`_rule_based_decision()`**: Threshold-based fallback that checks velocity, KE trends, and pressure variance

### `agent_loop.py`

The main orchestrator that runs the full pipeline:

1. Loads the HDF5 fluid data
2. For each timestep: extracts heuristics, updates memory buffer, queries the LLM (every 5 timesteps), and logs the decision
3. Downsamples the velocity fields to 64x16 for the dashboard
4. Writes `results.json` containing metadata, full timeseries, all interventions with reasoning, and downsampled field data

### `dashboard/src/App.jsx`

A single-file React application that renders the complete report:

- **Header**: Project title and data source metadata
- **Stats cards**: Timesteps, anomalies, interventions, peak velocity
- **Metrics chart**: Area chart of velocity and kinetic energy over time, with dashed vertical lines marking each intervention point
- **Decision log**: Full list of all LLM interventions with reasoning, target quadrant, and reduction percentage — each card color-coded by action type

## 5. Setup and Running

### Prerequisites

- Python 3.10+
- Node.js 18+
- LM Studio with Qwen 3.5 2B (or any OpenAI-compatible local LLM)

### Python Backend

```bash
# Create virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -e .

# Configure LLM (copy .env.example to .env and edit)
cp .env.example .env

# Run the agent
python agent_loop.py
```

### Dashboard

```bash
cd dashboard
npm install
npm run dev        # Development server
npm run build      # Production build
```

### Deploy to GitHub Pages

Push to GitHub. The GitHub Action at `.github/workflows/deploy.yml` automatically builds the dashboard and deploys to Pages on every push to `main`.

## 6. Results Summary

Running the agent on 50 timesteps of Rayleigh-Bénard convection data produced **15 LLM-driven interventions** with escalating responses:

| Phase | Timesteps | Action | Rationale |
|-------|-----------|--------|-----------|
| Early Warning | T=20-24 | Boundary Damper | Velocity trending upward, deploying dampers at hotspot Q2 |
| Escalation | T=30-34 | Reduce Inflow Pressure | KE exceeded threshold and continuing to rise |
| Critical | T=35-39 | Cooling Alert | Velocity exceeded critical threshold, emergency cooling activated |

The agent demonstrated trend-aware reasoning — it didn't wait for absolute thresholds to be breached but identified acceleration patterns and escalated its response proportionally.
