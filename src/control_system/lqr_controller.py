import numpy as np
from scipy.linalg import solve_continuous_are


class LQRController:
    """
    Linear Quadratic Regulator for aircraft pitch control.

    State vector:
        x1 = pitch angle (rad)
        x2 = pitch rate (rad/s)

    Control input:
        u = elevator deflection (rad)
    """

    def __init__(self, state_space, Q=None, R=None):

        self.A = state_space["A"]
        self.B = state_space["B"]

        # State weighting matrix
        self.Q = np.diag([10.0, 1.0]) if Q is None else np.asarray(Q, dtype=float)

        # Control effort weighting matrix
        self.R = np.array([[1.0]]) if R is None else np.asarray(R, dtype=float)

        # Solve the continuous-time algebraic Riccati equation
        self.P = solve_continuous_are(self.A, self.B, self.Q, self.R)

        # Calculate optimal feedback gain
        self.K = np.linalg.solve(self.R, self.B.T @ self.P)

    def update(self, target_pitch, pitch_angle, pitch_rate):

        # State error relative to the desired pitch angle
        state_error = np.array([[pitch_angle - target_pitch], [pitch_rate]])

        # LQR control law: u = -Kx
        elevator_command = -self.K @ state_error

        return float(elevator_command.item())
