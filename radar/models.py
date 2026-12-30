from __future__ import annotations

import math
from dataclasses import dataclass

MAX_RANGE_CM = 400.0  # HC-SR04 datasheet ceiling; readings past this are junk.


@dataclass(frozen=True)
class Reading:
    """One ping: servo angle in degrees (0-180), distance in cm.

    distance_cm <= 0 means "no echo" (the firmware prints -1 on timeout).
    """

    angle_deg: float
    distance_cm: float

    def __post_init__(self) -> None:
        if not math.isfinite(self.angle_deg) or not 0.0 <= self.angle_deg <= 180.0:
            raise ValueError(f"angle out of range 0-180: {self.angle_deg!r}")
        if not math.isfinite(self.distance_cm):
            raise ValueError(f"distance is not finite: {self.distance_cm!r}")

    @property
    def has_echo(self) -> bool:
        return 0.0 < self.distance_cm <= MAX_RANGE_CM

    def to_xy(self) -> tuple[float, float]:
        """Cartesian point, origin at sensor, +y straight ahead (90 deg)."""
        rad = math.radians(self.angle_deg)
        return (self.distance_cm * math.cos(rad), self.distance_cm * math.sin(rad))


@dataclass(frozen=True)
class Cluster:
    """A run of neighbouring readings that probably hit the same object."""

    readings: tuple[Reading, ...]

    @property
    def count(self) -> int:
        return len(self.readings)

    @property
    def min_distance_cm(self) -> float:
        return min(r.distance_cm for r in self.readings)

    @property
    def mean_angle_deg(self) -> float:
        return sum(r.angle_deg for r in self.readings) / self.count

    @property
    def angle_span_deg(self) -> float:
        angles = [r.angle_deg for r in self.readings]
        return max(angles) - min(angles)

    def describe(self) -> str:
        return (
            f"obstacle near {self.mean_angle_deg:.0f} deg, "
            f"closest {self.min_distance_cm:.0f} cm, "
            f"{self.count} pings over {self.angle_span_deg:.0f} deg"
        )
