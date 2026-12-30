import sys
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from control_system.aircraft import Aircraft
from control_system.state_space import build_aircraft_state_space
from control_system.lqr_controller import LQRController


def main():

    aircraft = Aircraft()

    state_space = build_aircraft_state_space(aircraft.parameters)

    controller = LQRController(state_space)

    closed_loop_A = state_space["A"] - state_space["B"] @ controller.K

    poles = np.linalg.eigvals(closed_loop_A)

    target_pitch = np.radians(5.0)

    elevator_command = controller.update(
        target_pitch=target_pitch, pitch_angle=0.0, pitch_rate=0.0
    )

    print("\nLQR CONTROLLER TEST")
    print("-" * 35)

    print("\nFeedback gain:")
    print(controller.K)

    print("\nClosed-loop poles:")
    print(poles)

    print("\nStability:")
    if np.all(np.real(poles) < 0):
        print("Asymptotically stable")
    else:
        print("Not asymptotically stable")

    print("\nController response:")
    print(f"Target pitch: {np.degrees(target_pitch):.2f} degrees")
    print(f"Elevator command: {np.degrees(elevator_command):.4f} degrees")


if __name__ == "__main__":
    main()
