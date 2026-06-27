import os
import json
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing import Literal

load_dotenv()


class AgentAction(BaseModel):
    reasoning: str = Field(description="Step-by-step reasoning for the chosen action")
    action_type: Literal[
        "monitor_system",
        "reduce_inflow_pressure",
        "deploy_boundary_damper",
        "alert_cooling_system",
    ] = Field(description="The action to take")
    target_quadrant: Literal["Q1", "Q2", "Q3", "Q4", "ALL", "NONE"] = Field(
        description="Target quadrant for the action"
    )
    intervention_value: float = Field(
        description="Percentage reduction (0.0-1.0), 0.0 if no intervention"
    )


SYSTEM_PROMPT = """You are an autonomous Agentic System Engineer monitoring a 2D fluid dynamics pipeline.
You will receive a rolling history of system heuristics.

NORMAL STATE: Mean KE < 0.0002, Pressure Variance < 0.003
CRITICAL STATE: System failure occurs if Max Velocity > 0.12

YOUR TASK: Predict impending critical states based on acceleration trends.
If the system is approaching a critical state, select the appropriate intervention tool to stabilize the flow.
Do not intervene if trends are stable."""


def _rule_based_decision(memory_window: list) -> AgentAction:
    """Offline fallback: threshold-based decision when no LLM API key is set."""
    if not memory_window:
        return AgentAction(
            reasoning="No data available yet, continuing to monitor.",
            action_type="monitor_system",
            target_quadrant="NONE",
            intervention_value=0.0,
        )

    latest = memory_window[-1]
    recent_velocities = [s["max_velocity"] for s in memory_window]
    recent_ke = [s["mean_kinetic_energy"] for s in memory_window]

    max_v = latest["max_velocity"]
    mean_ke = latest["mean_kinetic_energy"]
    p_var = latest["pressure_variance"]
    hotspot = latest["quadrant_analysis"]

    velocity_trend = recent_velocities[-1] - recent_velocities[0] if len(recent_velocities) > 1 else 0
    ke_trend = recent_ke[-1] - recent_ke[0] if len(recent_ke) > 1 else 0

    if max_v > 0.12:
        return AgentAction(
            reasoning=f"CRITICAL: Max velocity {max_v:.4f} exceeds threshold 0.12. "
                      f"Velocity trending {'up' if velocity_trend > 0 else 'down'}. "
                      f"Hotspot at {hotspot}. Deploying emergency cooling.",
            action_type="alert_cooling_system",
            target_quadrant=hotspot,
            intervention_value=0.5,
        )

    if max_v > 0.10 and velocity_trend > 0.005:
        return AgentAction(
            reasoning=f"WARNING: Max velocity {max_v:.4f} is elevated and accelerating "
                      f"(trend +{velocity_trend:.4f}). Hotspot at {hotspot}. "
                      f"Deploying boundary damper to reduce flow instability.",
            action_type="deploy_boundary_damper",
            target_quadrant=hotspot,
            intervention_value=0.3,
        )

    if mean_ke > 0.0002 and ke_trend > 0.00005:
        return AgentAction(
            reasoning=f"WARNING: Mean KE {mean_ke:.6f} exceeds normal threshold 0.0002 "
                      f"and is rising (trend +{ke_trend:.6f}). Reducing inflow pressure.",
            action_type="reduce_inflow_pressure",
            target_quadrant="ALL",
            intervention_value=0.2,
        )

    if p_var > 0.003:
        return AgentAction(
            reasoning=f"NOTE: Pressure variance {p_var:.6f} is elevated (>0.003), "
                      f"indicating turbulent shedding at {hotspot}. Monitoring closely.",
            action_type="monitor_system",
            target_quadrant=hotspot,
            intervention_value=0.0,
        )

    return AgentAction(
        reasoning=f"System stable. Max velocity {max_v:.2f}, KE {mean_ke:.2f}, "
                  f"pressure var {p_var:.2f}. No intervention needed.",
        action_type="monitor_system",
        target_quadrant="NONE",
        intervention_value=0.0,
    )


def query_llm_with_tools(memory_window: list) -> AgentAction:
    """Query LLM with structured tool calling, or fall back to rule-based logic."""
    api_key = os.environ.get("OPENAI_API_KEY", "lm-studio")
    base_url = os.environ.get("OPENAI_BASE_URL", None)

    if not base_url and api_key == "lm-studio":
        base_url = "http://localhost:1234/v1"

    if not api_key and not base_url:
        return _rule_based_decision(memory_window)

    try:
        from openai import OpenAI
        client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=30.0,
            max_retries=0,
        )

        context_str = json.dumps(
            [
                {
                    "max_v": s["max_velocity"],
                    "mean_ke": s["mean_kinetic_energy"],
                    "pressure_var": s["pressure_variance"],
                    "hotspot": s["quadrant_analysis"],
                }
                for s in memory_window
            ],
            indent=2,
        )

        model = os.environ.get("LLM_MODEL", "qwen")
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Current system state history:\n{context_str}"},
            ],
            tools=[
                {
                    "type": "function",
                    "function": {
                        "name": "take_action",
                        "description": "Take an action on the fluid dynamics system",
                        "parameters": AgentAction.model_json_schema(),
                    },
                }
            ],
            tool_choice="required",
        )

        msg = response.choices[0].message

        if msg.tool_calls:
            args = json.loads(msg.tool_calls[0].function.arguments)
        elif msg.content:
            match = __import__("re").search(r"\{[^{}]*\}", msg.content)
            args = json.loads(match.group()) if match else None
        else:
            args = None

        if args:
            return AgentAction(**args)
        return _rule_based_decision(memory_window)

    except Exception as e:
        print(f"LLM query failed ({e}), falling back to rule-based logic")
        return _rule_based_decision(memory_window)
