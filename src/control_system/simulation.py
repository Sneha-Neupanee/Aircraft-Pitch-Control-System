
import numpy as np
import math

from control_system.aircraft import Aircraft
from control_system.controller import PIDController


def simulate_elevator_response(
    elevator_deg,
    duration=10.0,
    dt=0.02
):
    """Simulate aircraft response to a constant elevator input."""

    aircraft = Aircraft()

    time = np.arange(0.0, duration + dt, dt)

    pitch_angle = []
    pitch_rate = []

    elevator_rad = np.deg2rad(elevator_deg)

    for _ in time:
        angle, rate = aircraft.update(elevator_rad, dt)

        pitch_angle.append(np.rad2deg(angle))
        pitch_rate.append(np.rad2deg(rate))

    return {
        "time": time,
        "pitch_angle": np.array(pitch_angle),
        "pitch_rate": np.array(pitch_rate),
    }


def simulate_pitch_control(
    target_pitch_deg,
    duration=10.0,
    dt=0.02
):
    """
    Simulate automatic pitch control using a PID controller.
    The controller calculates elevator commands in degrees.
    """

    aircraft = Aircraft()
    controller = PIDController()

    time = np.arange(0.0, duration + dt, dt)

    pitch_angle = []
    pitch_rate = []
    elevator_command = []

    for _ in time:

        # Read aircraft state
        current_pitch = math.degrees(aircraft.pitch_angle)

        current_pitch_rate = math.degrees(
            aircraft.pitch_rate
        )

        # PID calculates the elevator command
        elevator_deg = controller.update(
            setpoint=target_pitch_deg,
            measurement=current_pitch,
            dt=dt
        )

        # Aircraft model expects elevator input in radians
        aircraft.update(
            elevator_deflection=math.radians(elevator_deg),
            dt=dt
        )

        # Record simulation data
        pitch_angle.append(
            math.degrees(aircraft.pitch_angle)
        )

        pitch_rate.append(
            math.degrees(aircraft.pitch_rate)
        )

        elevator_command.append(elevator_deg)

    return {
        "time": time,
        "pitch_angle": np.array(pitch_angle),
        "pitch_rate": np.array(pitch_rate),
        "elevator_command": np.array(elevator_command),
        "target_pitch": target_pitch_deg,
    }
