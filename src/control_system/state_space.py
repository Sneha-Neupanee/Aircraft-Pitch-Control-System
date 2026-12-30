import numpy as np


def build_aircraft_state_space(aircraft_parameters):
    """
    Construct the continuous-time state-space model
    of the simplified aircraft pitch dynamics.

    States:
        x1 = pitch angle (theta), radians
        x2 = pitch rate (q), radians/second

    Input:
        u = elevator deflection, radians

    Output:
        y = pitch angle, radians
    """

    p = aircraft_parameters

    A = np.array(
        [
            [0.0, 1.0],
            [0.0, -p.pitch_damping / p.pitch_inertia],
        ]
    )

    B = np.array(
        [
            [0.0],
            [p.elevator_effectiveness / p.pitch_inertia],
        ]
    )

    C = np.array(
        [
            [1.0, 0.0],
        ]
    )

    D = np.array(
        [
            [0.0],
        ]
    )

    return {
        "A": A,
        "B": B,
        "C": C,
        "D": D,
    }


def analyze_control_properties(state_space):
    """
    Calculate controllability and observability
    of the aircraft state-space model.
    """

    A = state_space["A"]
    B = state_space["B"]
    C = state_space["C"]

    n = A.shape[0]

    # Controllability matrix: [B, AB, A²B, ...]
    controllability_matrix = B

    for _ in range(1, n):
        controllability_matrix = np.hstack(
            (controllability_matrix, np.linalg.matrix_power(A, _) @ B)
        )

    # Observability matrix: [C; CA; CA²; ...]
    observability_matrix = C

    for _ in range(1, n):
        observability_matrix = np.vstack(
            (observability_matrix, C @ np.linalg.matrix_power(A, _))
        )

    controllability_rank = np.linalg.matrix_rank(controllability_matrix)

    observability_rank = np.linalg.matrix_rank(observability_matrix)

    return {
        "controllability_matrix": controllability_matrix,
        "observability_matrix": observability_matrix,
        "controllability_rank": controllability_rank,
        "observability_rank": observability_rank,
        "is_controllable": controllability_rank == n,
        "is_observable": observability_rank == n,
    }
