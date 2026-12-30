from __future__ import annotations

import statistics

from .models import Cluster, Reading


def valid_readings(readings: list[Reading]) -> list[Reading]:
    """Echoes only, sorted by angle."""
    return sorted((r for r in readings if r.has_echo), key=lambda r: r.angle_deg)


def median_smooth(readings: list[Reading], window: int = 3) -> list[Reading]:
    """Median-filter distances over a small angle window.

    HC-SR04 readings occasionally spike; a median of 3 kills single-ping
    spikes without smearing real edges as much as a mean would.
    """
    if window < 1 or window % 2 == 0:
        raise ValueError("window must be a positive odd number")
    ordered = valid_readings(readings)
    half = window // 2
    smoothed = []
    for i, reading in enumerate(ordered):
        chunk = ordered[max(0, i - half) : i + half + 1]
        smoothed.append(
            Reading(reading.angle_deg, statistics.median(r.distance_cm for r in chunk))
        )
    return smoothed


def cluster_obstacles(
    readings: list[Reading],
    max_angle_gap_deg: float = 8.0,
    max_distance_jump_cm: float = 25.0,
    min_points: int = 2,
) -> list[Cluster]:
    """Group neighbouring pings into obstacles.

    A new cluster starts when the servo stepped too far (missed pings /
    no-echo gap) or the distance jumps, which usually means the beam
    moved off one object onto whatever is behind it. Clusters smaller
    than min_points are dropped as likely noise.
    """
    if min_points < 1:
        raise ValueError("min_points must be >= 1")
    ordered = valid_readings(readings)
    groups: list[list[Reading]] = []
    for reading in ordered:
        if groups:
            prev = groups[-1][-1]
            angle_gap = reading.angle_deg - prev.angle_deg
            jump = abs(reading.distance_cm - prev.distance_cm)
            if angle_gap <= max_angle_gap_deg and jump <= max_distance_jump_cm:
                groups[-1].append(reading)
                continue
        groups.append([reading])
    return [Cluster(tuple(g)) for g in groups if len(g) >= min_points]


def nearest_obstacle(clusters: list[Cluster]) -> Cluster | None:
    if not clusters:
        return None
    return min(clusters, key=lambda c: c.min_distance_cm)
