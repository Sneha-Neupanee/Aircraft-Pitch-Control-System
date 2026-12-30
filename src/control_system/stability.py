import numpy as np


def analyze_aircraft_stability(aircraft_parameters):
    """
    Analyze the open-loop longitudinal pitch model
    using its state-space system matrix.

    States:
        x1 = pitch angle (theta)
        x2 = pitch rate (q)
    """

    p = aircraft_parameters

    A = np.array(
        [
            [0.0, 1.0],
            [0.0, -p.pitch_damping / p.pitch_inertia],
        ]
    )

    eigenvalues = np.linalg.eigvals(A)

    if np.all(np.real(eigenvalues) < -1e-9):
        stability = "Asymptotically stable"
    elif np.any(np.real(eigenvalues) > 1e-9):
        stability = "Unstable"
    else:
        stability = "Marginally stable"

    return {
        "A_matrix": A,
        "poles": eigenvalues,
        "stability": stability,
    }
