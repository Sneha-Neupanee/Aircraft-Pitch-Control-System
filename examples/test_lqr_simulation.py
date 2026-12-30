import sys
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from control_system.simulation import simulate_lqr_pitch_control


def main():

    result = simulate_lqr_pitch_control(
        target_pitch_deg=5.0,
        duration=10.0,
        dt=0.02,
    )

    print("\nLQR SIMULATION TEST")
    print("-" * 40)

    print(f"Target pitch: {result['target_pitch']:.2f} degrees")
    print(f"Final pitch: {result['pitch_angle'][-1]:.4f} degrees")
    print(f"Final pitch rate: {result['pitch_rate'][-1]:.4f} deg/s")
    print(
        f"Maximum elevator command: {np.max(np.abs(result['elevator_command'])):.4f} degrees"
    )
    print(
        f"Maximum actual elevator: {np.max(np.abs(result['elevator_deflection'])):.4f} degrees"
    )

    print("\nFinal tracking error:")
    print(f"{abs(result['target_pitch'] - result['pitch_angle'][-1]):.4f} degrees")


if __name__ == "__main__":
    main()
