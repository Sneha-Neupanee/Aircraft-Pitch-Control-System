from dataclasses import dataclass


@dataclass
class PIDParameters:
    kp: float = 1.0
    ki: float = 0.1
    kd: float = 0.5


class PIDController:

    def __init__(self, parameters=None, output_min=-20.0, output_max=20.0):
        self.parameters = parameters or PIDParameters()

        self.output_min = output_min
        self.output_max = output_max

        self.integral = 0.0
        self.previous_measurement = None

    def reset(self):
        self.integral = 0.0
        self.previous_measurement = None

    def update(self, setpoint, measurement, dt):

        if dt <= 0:
            raise ValueError("Time step must be positive.")

        error = setpoint - measurement

        # Proportional term
        proportional = self.parameters.kp * error

        # Derivative on measurement
        if self.previous_measurement is None:
            derivative = 0.0
        else:
            derivative = (measurement - self.previous_measurement) / dt

        derivative_term = -self.parameters.kd * derivative

        # Integral term with basic anti-windup
        candidate_integral = self.integral + error * dt

        candidate_output = (
            proportional + self.parameters.ki * candidate_integral + derivative_term
        )

        if (
            self.output_min <= candidate_output <= self.output_max
            or (candidate_output > self.output_max and error < 0)
            or (candidate_output < self.output_min and error > 0)
        ):
            self.integral = candidate_integral

        integral_term = self.parameters.ki * self.integral

        output = proportional + integral_term + derivative_term

        output = max(self.output_min, min(self.output_max, output))

        self.previous_measurement = measurement

        return output
