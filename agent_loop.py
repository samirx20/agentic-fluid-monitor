import json
import base64
import io
import h5py
import numpy as np
from sensor import extract_heuristics
from memory_buffer import MemoryBuffer
from brain import query_llm_with_tools


def render_velocity_heatmap(velocity_magnitude: np.ndarray, timestep: int) -> str:
    """Render velocity magnitude as a base64-encoded PNG."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(10, 3), dpi=100)
    im = ax.imshow(
        velocity_magnitude.T,
        cmap="inferno",
        aspect="auto",
        origin="lower",
        vmin=0,
        vmax=10,
    )
    ax.set_title(f"Velocity Magnitude — Timestep {timestep}", color="white", fontsize=12)
    ax.set_xlabel("X", color="white")
    ax.set_ylabel("Y", color="white")
    ax.tick_params(colors="white")
    fig.patch.set_facecolor("#1a1a2e")
    ax.set_facecolor("#1a1a2e")
    plt.colorbar(im, ax=ax, label="|V|", shrink=0.8)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def run_simulation(file_path: str, output_path: str = "results.json"):
    """Main agent loop: sense → memory → reason → act → output results.json."""
    print(f"Loading data from {file_path}...")
    dataset = h5py.File(file_path, "r")
    fluid_data = dataset["fluid_data"]
    n_timesteps = fluid_data.shape[0]
    print(f"Loaded {n_timesteps} timesteps, grid {fluid_data.shape[1]}x{fluid_data.shape[2]}")

    memory = MemoryBuffer(maxlen=5)
    timeseries = []
    interventions = []
    snapshot_indices = set()

    velocity_max = 0

    for t in range(n_timesteps):
        frame = fluid_data[t]
        heuristics = extract_heuristics(frame)
        memory.add_state(heuristics)

        velocity_max = max(velocity_max, heuristics["max_velocity"])

        action = query_llm_with_tools(memory.get_last_n(5))

        entry = {
            "t": t,
            "max_velocity": round(heuristics["max_velocity"], 4),
            "mean_ke": round(heuristics["mean_kinetic_energy"], 4),
            "pressure_var": round(heuristics["pressure_variance"], 4),
            "quadrant": heuristics["quadrant_analysis"],
            "action": action.action_type if action.action_type != "monitor_system" else None,
        }
        timeseries.append(entry)

        if action.action_type != "monitor_system":
            interventions.append({
                "t": t,
                "reasoning": action.reasoning,
                "action_type": action.action_type,
                "target": action.target_quadrant,
                "value": action.intervention_value,
            })
            snapshot_indices.add(t)
            print(f"  [T={t}] INTERVENTION: {action.action_type} at {action.target_quadrant}")
            print(f"    Reasoning: {action.reasoning[:100]}...")

        if t == 0 or t == n_timesteps // 2:
            snapshot_indices.add(t)

    print(f"\nGenerating {len(snapshot_indices)} field snapshots...")
    field_snapshots = []
    for t in sorted(snapshot_indices):
        frame = fluid_data[t]
        velocity_mag = np.sqrt(frame[:, :, 0] ** 2 + frame[:, :, 1] ** 2)
        img_b64 = render_velocity_heatmap(velocity_mag, t)

        is_intervention = any(s["t"] == t for s in interventions)
        label = "Intervention" if is_intervention else ("Normal" if t == 0 else "Mid-simulation")

        field_snapshots.append({
            "t": t,
            "label": label,
            "image_base64": img_b64,
        })
        print(f"  Snapshot at t={t} ({label})")

    results = {
        "metadata": {
            "source": "The Well - Rayleigh Benard (Rayleigh=1e6, Prandtl=1)",
            "timesteps": n_timesteps,
            "grid": f"{fluid_data.shape[1]}x{fluid_data.shape[2]}",
            "channels": "U, V, P",
            "max_velocity_reached": round(velocity_max, 4),
        },
        "timeseries": timeseries,
        "interventions": interventions,
        "field_snapshots": field_snapshots,
    }

    with open(output_path, "w") as f:
        json.dump(results, f)

    dataset.close()
    print(f"\nResults saved to {output_path}")
    print(f"Total timesteps: {n_timesteps}")
    print(f"Interventions: {len(interventions)}")
    print(f"Max velocity reached: {velocity_max:.4f}")

    return results


def main():
    run_simulation("data/fluid_data.hdf5")


if __name__ == "__main__":
    main()
