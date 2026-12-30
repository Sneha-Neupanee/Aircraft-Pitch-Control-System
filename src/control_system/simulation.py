import numpy as np
import math

from control_system.aircraft import Aircraft
from control_system.controller import PIDController
from control_system.actuator import ElevatorActuator
from control_system.state_space import build_aircraft_state_space
from control_system.lqr_controller import LQRController


def simulate_elevator_response(
    elevator_deg,
    duration=10.0,
    dt=0.02,
    gust_moment=0.0,
    gust_start=2.0,
    gust_duration=1.0,
):
    """Simulate aircraft response to a constant manual elevator input."""

    aircraft = Aircraft()
    actuator = ElevatorActuator()

    time = np.arange(0.0, duration + dt, dt)

    pitch_angle = []
    pitch_rate = []
    elevator_command = []
    elevator_deflection = []
    disturbance_history = []

    requested_elevator = math.radians(elevator_deg)

    for t in time:

        disturbance = (
            gust_moment if gust_start <= t < gust_start + gust_duration else 0.0
        )

        actual_elevator = actuator.update(requested_elevator, dt)

        angle, rate = aircraft.update(
            actual_elevator, dt, disturbance_moment=disturbance
        )

        pitch_angle.append(math.degrees(angle))
        pitch_rate.append(math.degrees(rate))

        elevator_command.append(elevator_deg)
        elevator_deflection.append(math.degrees(actual_elevator))
        disturbance_history.append(disturbance)

    return {
        "time": time,
        "pitch_angle": np.array(pitch_angle),
        "pitch_rate": np.array(pitch_rate),
        "elevator_command": np.array(elevator_command),
        "elevator_deflection": np.array(elevator_deflection),
        "disturbance_moment": np.array(disturbance_history),
    }


def simulate_pitch_control(
    target_pitch_deg,
    duration=10.0,
    dt=0.02,
    gust_moment=0.0,
    gust_start=2.0,
    gust_duration=1.0,
):
    """Simulate automatic pitch control using PID and elevator actuator."""

    aircraft = Aircraft()
    controller = PIDController()
    actuator = ElevatorActuator()

    time = np.arange(0.0, duration + dt, dt)

    pitch_angle = []
    pitch_rate = []
    elevator_command = []
    elevator_deflection = []
    disturbance_history = []

    for t in time:

        disturbance = (
            gust_moment if gust_start <= t < gust_start + gust_duration else 0.0
        )

        current_pitch = math.degrees(aircraft.pitch_angle)

        requested_elevator_deg = controller.update(
            setpoint=target_pitch_deg, measurement=current_pitch, dt=dt
        )

        actual_elevator = actuator.update(math.radians(requested_elevator_deg), dt)

        aircraft.update(
            elevator_deflection=actual_elevator,
            dt=dt,
            disturbance_moment=disturbance,
        )

        pitch_angle.append(math.degrees(aircraft.pitch_angle))
        pitch_rate.append(math.degrees(aircraft.pitch_rate))
        elevator_command.append(requested_elevator_deg)
        elevator_deflection.append(math.degrees(actual_elevator))
        disturbance_history.append(disturbance)

    return {
        "time": time,
        "pitch_angle": np.array(pitch_angle),
        "pitch_rate": np.array(pitch_rate),
        "elevator_command": np.array(elevator_command),
        "elevator_deflection": np.array(elevator_deflection),
        "disturbance_moment": np.array(disturbance_history),
        "target_pitch": target_pitch_deg,
    }


def simulate_lqr_pitch_control(
    target_pitch_deg,
    duration=10.0,
    dt=0.02,
    gust_moment=0.0,
    gust_start=2.0,
    gust_duration=1.0,
):
    """Simulate automatic pitch control using LQR and elevator actuator."""

    aircraft = Aircraft()

    state_space = build_aircraft_state_space(aircraft.parameters)

    controller = LQRController(state_space)
    actuator = ElevatorActuator()

    time = np.arange(0.0, duration + dt, dt)

    pitch_angle = []
    pitch_rate = []
    elevator_command = []
    elevator_deflection = []
    disturbance_history = []

    target_pitch_rad = math.radians(target_pitch_deg)

    for t in time:

        disturbance = (
            gust_moment if gust_start <= t < gust_start + gust_duration else 0.0
        )

        requested_elevator_rad = controller.update(
            target_pitch=target_pitch_rad,
            pitch_angle=aircraft.pitch_angle,
            pitch_rate=aircraft.pitch_rate,
        )

        actual_elevator = actuator.update(requested_elevator_rad, dt)

        aircraft.update(
            elevator_deflection=actual_elevator,
            dt=dt,
            disturbance_moment=disturbance,
        )

        pitch_angle.append(math.degrees(aircraft.pitch_angle))
        pitch_rate.append(math.degrees(aircraft.pitch_rate))
        elevator_command.append(math.degrees(requested_elevator_rad))
        elevator_deflection.append(math.degrees(actual_elevator))
        disturbance_history.append(disturbance)

    return {
        "time": time,
        "pitch_angle": np.array(pitch_angle),
        "pitch_rate": np.array(pitch_rate),
        "elevator_command": np.array(elevator_command),
        "elevator_deflection": np.array(elevator_deflection),
        "disturbance_moment": np.array(disturbance_history),
        "target_pitch": target_pitch_deg,
    }
