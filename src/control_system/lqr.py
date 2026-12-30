import numpy as np
from scipy.linalg import solve_continuous_are

from control_system.state_space import build_aircraft_state_space


class LQRController:
    """Linear Quadratic Regulator for aircraft pitch control."""

    def __init__(
        self,
        aircraft_parameters,
        Q=None,
        R=None,
    ):
        state_space = build_aircraft_state_space(aircraft_parameters)

        self.A = state_space["A"]
        self.B = state_space["B"]

        # State and control weighting matrices
        self.Q = np.diag([100.0, 10.0]) if Q is None else np.asarray(Q, dtype=float)

        self.R = np.array([[1.0]]) if R is None else np.asarray(R, dtype=float)

        # Solve the continuous-time algebraic Riccati equation
        self.P = solve_continuous_are(
            self.A,
            self.B,
            self.Q,
            self.R,
        )

        # Calculate optimal feedback gain
        self.K = np.linalg.solve(
            self.R,
            self.B.T @ self.P,
        )

    def update(self, target_pitch, pitch_angle, pitch_rate):
        """
        Calculate elevator command.

        All angles and angular rates are in radians.
        Returns elevator command in radians.
        """

        state_error = np.array(
            [
                [pitch_angle - target_pitch],
                [pitch_rate],
            ]
        )

        elevator_command = -self.K @ state_error

        return float(elevator_command[0, 0])
