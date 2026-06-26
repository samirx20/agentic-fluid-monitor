import numpy as np
import h5py


def extract_heuristics(fluid_data: np.ndarray) -> dict:
    """Extract macroscopic statistics from a single timestep of fluid data.

    Args:
        fluid_data: Array of shape (x, y, 3) with channels [U, V, P].

    Returns:
        Dict with max_velocity, mean_kinetic_energy, pressure_variance,
        quadrant_analysis (hotspot quadrant label), and quadrant_max_velocities.
    """
    U = fluid_data[:, :, 0]
    V = fluid_data[:, :, 1]
    P = fluid_data[:, :, 2]

    velocity_magnitude = np.sqrt(U**2 + V**2)
    max_velocity = float(np.max(velocity_magnitude))
    mean_kinetic_energy = float(np.mean(0.5 * (U**2 + V**2)))
    pressure_variance = float(np.var(P))

    h, w = U.shape
    half_h, half_w = h // 2, w // 2

    quadrants = {
        "Q1": velocity_magnitude[:half_h, half_w:],
        "Q2": velocity_magnitude[:half_h, :half_w],
        "Q3": velocity_magnitude[half_h:, :half_w],
        "Q4": velocity_magnitude[half_h:, half_w:],
    }

    quadrant_max_velocities = {q: float(np.max(q_data)) for q, q_data in quadrants.items()}
    hotspot = max(quadrant_max_velocities, key=quadrant_max_velocities.get)

    return {
        "max_velocity": max_velocity,
        "mean_kinetic_energy": mean_kinetic_energy,
        "pressure_variance": pressure_variance,
        "quadrant_analysis": hotspot,
        "quadrant_max_velocities": quadrant_max_velocities,
    }
