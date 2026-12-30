from dataclasses import dataclass
import math


@dataclass
class ActuatorParameters:
    max_deflection: float = math.radians(20.0)
    max_rate: float = math.radians(60.0)
    time_constant: float = 0.15


class ElevatorActuator:

    def __init__(self, parameters=None):
        self.parameters = parameters or ActuatorParameters()
        self.deflection = 0.0

    def update(self, command, dt):

        if dt <= 0:
            raise ValueError("Time step must be positive.")

        p = self.parameters

        # Limit requested elevator position
        command = max(-p.max_deflection, min(p.max_deflection, command))

        # First-order actuator response
        rate = (command - self.deflection) / p.time_constant

        # Limit actuator movement rate
        rate = max(-p.max_rate, min(p.max_rate, rate))

        # Update actual elevator position
        self.deflection += rate * dt

        self.deflection = max(-p.max_deflection, min(p.max_deflection, self.deflection))

        return self.deflection
