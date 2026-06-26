# Agentic Fluid Dynamics Monitor

An LLM-powered agentic system that monitors 2D Rayleigh-Bénard convection simulations, detects anomalies through trend analysis, and makes structured intervention decisions.

## Why an LLM?

Simple threshold-based monitoring works for deterministic systems. But fluid dynamics is chaotic — a single velocity spike might be noise, while a *growing trend* over several timesteps signals genuine instability. An LLM reasons over temporal context, identifies acceleration patterns, and predicts impending critical states *before* they hit absolute thresholds.

## Architecture

```
┌─────────────┐     ┌─────────────────┐     ┌──────────┐     ┌────────────┐
│  sensor.py  │────▶│ memory_buffer.py│────▶│ brain.py │────▶│ agent_loop │
│ (heuristics)│     │ (sliding window)│     │ (LLM)    │     │ (actuator) │
└─────────────┘     └─────────────────┘     └──────────┘     └─────┬──────┘
                                                                    │
                                                           results.json
                                                                    │
                                                              ┌─────▼──────┐
                                                              │  Dashboard  │
                                                              │  (React)    │
                                                              └────────────┘
```

## Data

Source: [The Well](https://github.com/PolymathicAI/the_well) — Rayleigh-Bénard convection dataset (Rayleigh=1e6, Prandtl=1).

- 50 timesteps, 512×128 grid
- Channels: U (x-velocity), V (y-velocity), P (pressure)

## Setup

### Python Backend

```bash
pip install -e .
```

### Run the Agent

```bash
python agent_loop.py
```

Optional: set `OPENAI_API_KEY` for LLM-powered decisions (falls back to rule-based logic without it).

### React Dashboard

```bash
cd dashboard
npm install
npm run dev
```

## Deploy to GitHub Pages

1. Run `python agent_loop.py` to generate `results.json`
2. Copy `results.json` to `dashboard/public/`
3. `cd dashboard && npm run build`
4. Push to GitHub — the GitHub Action deploys `dist/` to Pages

## Output

- `results.json` — full timeseries, interventions with reasoning, base64-encoded field snapshots
- Dashboard at `https://<user>.github.io/<repo>`
