from __future__ import annotations

import random
from dataclasses import dataclass

from .models import Reading


@dataclass(frozen=True)
class SimObstacle:
    center_angle_deg: float
    half_width_deg: float
    distance_cm: float


# A desk, a wall corner and a chair leg, roughly. Made-up scene, labelled as such.
DEFAULT_SCENE = (
    SimObstacle(35.0, 12.0, 85.0),
    SimObstacle(90.0, 20.0, 140.0),
    SimObstacle(150.0, 6.0, 55.0),
)


def simulate_sweep(
    scene: tuple[SimObstacle, ...] = DEFAULT_SCENE,
    step_deg: float = 3.0,
    noise_cm: float = 2.0,
    miss_rate: float = 0.05,
    seed: int = 42,
) -> list[Reading]:
    """Fake one 0-180 sweep so the host code can be tested without hardware.

    Nearest obstacle covering the beam angle wins. A small miss rate
    produces no-echo (-1) readings like a real HC-SR04 on a soft surface.
    """
    if step_deg <= 0:
        raise ValueError("step_deg must be positive")
    if not 0.0 <= miss_rate < 1.0:
        raise ValueError("miss_rate must be in [0, 1)")
    rng = random.Random(seed)
    readings = []
    angle = 0.0
    while angle <= 180.0 + 1e-9:
        hits = [
            o.distance_cm
            for o in scene
            if abs(angle - o.center_angle_deg) <= o.half_width_deg
        ]
        if hits and rng.random() >= miss_rate:
            distance = min(hits) + rng.uniform(-noise_cm, noise_cm)
            readings.append(Reading(round(angle, 2), round(max(distance, 2.0), 1)))
        else:
            readings.append(Reading(round(angle, 2), -1.0))
        angle += step_deg
    return readings
