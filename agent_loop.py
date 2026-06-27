import json
import h5py
import numpy as np
from sensor import extract_heuristics
from memory_buffer import MemoryBuffer
from brain import query_llm_with_tools

TURBO_LUT = [
    [48,18,59],[70,12,93],[86,20,115],[98,32,133],[106,46,147],
    [109,62,158],[107,78,167],[100,93,173],[89,108,177],[76,122,180],
    [62,135,181],[49,147,181],[38,158,180],[31,168,177],[30,178,172],
    [36,187,165],[49,195,156],[67,202,145],[89,208,132],[115,213,117],
    [143,217,100],[173,220,80],[203,222,57],[229,222,33],[250,219,16],
    [264,214,4],[270,206,0],[271,196,0],[268,184,0],[261,169,0],
    [252,151,0],[239,129,0],[224,103,0],
]

def turbo(t):
    t = max(0.0, min(1.0, t))
    idx = t * (len(TURBO_LUT) - 1)
    i = int(idx)
    f = idx - i
    a = TURBO_LUT[min(i, len(TURBO_LUT)-1)]
    b = TURBO_LUT[min(i+1, len(TURBO_LUT)-1)]
    return [int(a[j]+(b[j]-a[j])*f) for j in range(3)]

def downsample(arr, factor):
    h, w = arr.shape
    nh, nw = h // factor, w // factor
    return arr[:nh*factor, :nw*factor].reshape(nh, factor, nw, factor).mean(axis=(1, 3))

def run_simulation(file_path, output_path="results.json"):
    print(f"Loading {file_path}...")
    dataset = h5py.File(file_path, "r")
    fluid_data = dataset["fluid_data"]
    if fluid_data.ndim == 5:
        fluid_data = fluid_data[0]
    n_timesteps = fluid_data.shape[0]
    print(f"  {n_timesteps} timesteps, {fluid_data.shape[1]}x{fluid_data.shape[2]} grid")

    memory = MemoryBuffer(maxlen=5)
    timeseries = []
    interventions = []
    v_max = 0
    last_action = None
    LLM_INTERVAL = 5

    for t in range(n_timesteps):
        frame = fluid_data[t]
        h = extract_heuristics(frame)
        memory.add_state(h)
        v_max = max(v_max, h["max_velocity"])

        if t % LLM_INTERVAL == 0:
            last_action = query_llm_with_tools(memory.get_last_n(5))
        action = last_action

        timeseries.append({
            "t": t,
            "v": round(h["max_velocity"], 6),
            "ke": round(h["mean_kinetic_energy"], 6),
            "pv": round(h["pressure_variance"], 6),
            "q": h["quadrant_analysis"],
            "a": action.action_type if action.action_type != "monitor_system" else None,
        })

        if action.action_type != "monitor_system":
            interventions.append({
                "t": t, "reasoning": action.reasoning,
                "type": action.action_type,
                "target": action.target_quadrant,
                "value": action.intervention_value,
            })
            print(f"  T={t}: {action.action_type} at {action.target_quadrant}")

    ds = 8
    gh, gw = fluid_data.shape[1] // ds, fluid_data.shape[2] // ds
    print(f"  Downsampling to {gw}x{gh}...")

    U_list, V_list = [], []
    for t in range(n_timesteps):
        f = fluid_data[t]
        U_list.append(downsample(f[:,:,0], ds).astype(np.float16).tolist())
        V_list.append(downsample(f[:,:,1], ds).astype(np.float16).tolist())

    results = {
        "meta": {
            "src": "The Well - Rayleigh Benard (Ra=1e6, Pr=1)",
            "n": n_timesteps, "w": gw, "h": gh,
            "vmax": round(float(v_max), 6),
        },
        "ts": timeseries,
        "int": interventions,
        "U": U_list,
        "V": V_list,
    }

    with open(output_path, "w") as f:
        json.dump(results, f)
    dataset.close()

    sz = len(json.dumps(results)) / 1e6
    print(f"  Saved {output_path} ({sz:.1f} MB), {len(interventions)} interventions")
    return results

def main():
    run_simulation("data/fluid_data.hdf5")

if __name__ == "__main__":
    main()
