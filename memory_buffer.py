import json
from collections import deque


class MemoryBuffer:
    """Sliding window of recent system states for LLM context."""

    def __init__(self, maxlen: int = 5):
        self.buffer = deque(maxlen=maxlen)

    def add_state(self, state: dict) -> None:
        self.buffer.append(state)

    def get_context(self) -> str:
        """Return last N states as a JSON string for the LLM prompt."""
        context = {}
        for i, state in enumerate(reversed(list(self.buffer))):
            key = f"t-{i}" if i > 0 else "t-0"
            context[key] = {
                "mean_ke": round(state["mean_kinetic_energy"], 4),
                "max_v": round(state["max_velocity"], 4),
                "pressure_var": round(state["pressure_variance"], 4),
                "hotspot": state["quadrant_analysis"],
            }
        return json.dumps(context, indent=2)

    def get_last_n(self, n: int) -> list:
        return list(self.buffer)[-n:]

    def __len__(self):
        return len(self.buffer)
