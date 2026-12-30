from dataclasses import dataclass


@dataclass
class AircraftParameters:
    """Physical parameters for the simplified aircraft model."""

    pitch_inertia: float = 1800.0
    elevator_effectiveness: float = 12000.0
    pitch_damping: float = 900.0


class Aircraft:
    """Simplified aircraft longitudinal pitch dynamics."""

    def __init__(self, parameters=None):
        self.parameters = parameters or AircraftParameters()

        # Aircraft state
        self.pitch_angle = 0.0  # radians
        self.pitch_rate = 0.0  # radians per second

    def update(self, elevator_deflection, dt):
        """
        Advance the aircraft state by one time step.

        elevator_deflection: radians
        dt: time step in seconds
        """

        p = self.parameters

        # Pitch acceleration from elevator moment and damping
        pitch_acceleration = (
            p.elevator_effectiveness * elevator_deflection
            - p.pitch_damping * self.pitch_rate
        ) / p.pitch_inertia

        # Update pitch rate
        self.pitch_rate += pitch_acceleration * dt

        # Update pitch angle
        self.pitch_angle += self.pitch_rate * dt

        return self.pitch_angle, self.pitch_rate
