import numpy as np


def calculate_performance(time, response, target):
    """
    Calculate standard time-domain performance metrics.

    Returns rise time, overshoot, settling time,
    and steady-state error.
    """

    time = np.asarray(time, dtype=float)
    response = np.asarray(response, dtype=float)

    if len(time) != len(response):
        raise ValueError("Time and response arrays must have equal lengths.")

    if len(time) < 2:
        raise ValueError("At least two samples are required.")

    if not np.all(np.isfinite(time)) or not np.all(np.isfinite(response)):
        raise ValueError("Inputs must contain only finite values.")

    if np.any(np.diff(time) <= 0):
        raise ValueError("Time values must be strictly increasing.")

    initial = response[0]
    final_target = float(target)

    amplitude = final_target - initial

    if abs(amplitude) < 1e-9:
        return {
            "rise_time": None,
            "overshoot": None,
            "settling_time": None,
            "steady_state_error": abs(final_target - response[-1]),
        }

    direction = np.sign(amplitude)
    normalized = (response - initial) / amplitude

    # Rise time: time from 10% to 90% of target change
    t10_indices = np.where(normalized >= 0.1)[0]
    t90_indices = np.where(normalized >= 0.9)[0]

    rise_time = None

    if len(t10_indices) and len(t90_indices):
        t10 = time[t10_indices[0]]
        t90 = time[t90_indices[0]]

        if t90 >= t10:
            rise_time = float(t90 - t10)

    # Overshoot relative to target change
    peak = np.max(normalized)
    overshoot = max(0.0, float((peak - 1.0) * 100.0))

    # Settling time: last time outside the 2% target band
    tolerance = 0.02 * abs(amplitude)

    outside_band = np.where(np.abs(response - final_target) > tolerance)[0]

    if len(outside_band) == 0:
        settling_time = 0.0
    elif outside_band[-1] == len(time) - 1:
        settling_time = None
    else:
        settling_time = float(time[outside_band[-1] + 1])

    # Absolute final steady-state error
    steady_state_error = float(abs(final_target - response[-1]))

    return {
        "rise_time": rise_time,
        "overshoot": overshoot,
        "settling_time": settling_time,
        "steady_state_error": steady_state_error,
    }
