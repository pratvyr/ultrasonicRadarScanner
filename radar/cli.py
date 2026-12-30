from __future__ import annotations

import argparse
import sys

from .parser import parse_lines
from .processing import cluster_obstacles, median_smooth, nearest_obstacle
from .render import ascii_radar
from .simulator import simulate_sweep


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Process one ultrasonic radar sweep (simulated or from a file/stdin)."
    )
    ap.add_argument("--simulate", action="store_true",
                    help="use the built-in simulated scene instead of input")
    ap.add_argument("--seed", type=int, default=42, help="simulator seed")
    ap.add_argument("--step", type=float, default=3.0, help="simulator step, degrees")
    ap.add_argument("--file", help="file of 'angle,distance_cm' lines (default: stdin)")
    ap.add_argument("--range", type=float, default=200.0, help="plot range in cm")
    ap.add_argument("--no-smooth", action="store_true", help="skip median smoothing")
    args = ap.parse_args(argv)

    if args.simulate:
        readings = simulate_sweep(step_deg=args.step, seed=args.seed)
        errors: list[str] = []
        print(f"simulated sweep: {len(readings)} pings (seed {args.seed})")
    else:
        try:
            lines = open(args.file).readlines() if args.file else sys.stdin.readlines()
        except OSError as exc:
            print(f"cannot read input: {exc}", file=sys.stderr)
            return 2
        readings, errors = parse_lines(lines)
        for err in errors:
            print(f"skipped bad line: {err}", file=sys.stderr)
        if not readings:
            print("no readings parsed", file=sys.stderr)
            return 2

    echoes = [r for r in readings if r.has_echo]
    print(f"echoes: {len(echoes)}/{len(readings)} pings")
    processed = echoes if args.no_smooth else median_smooth(echoes)
    print(ascii_radar(processed, max_range_cm=args.range))
    clusters = cluster_obstacles(processed)
    if not clusters:
        print("no obstacles clustered")
    for cluster in clusters:
        print(cluster.describe())
    nearest = nearest_obstacle(clusters)
    if nearest is not None:
        print(f"nearest: {nearest.min_distance_cm:.0f} cm at {nearest.mean_angle_deg:.0f} deg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
