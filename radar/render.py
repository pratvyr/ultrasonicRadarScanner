from __future__ import annotations

from .models import Reading
from .processing import valid_readings


def ascii_radar(readings: list[Reading], width: int = 61, height: int = 16,
                max_range_cm: float = 200.0) -> str:
    """Draw a half-disc radar plot in text. Origin (sensor) bottom centre.

    Default 61x16 roughly compensates for terminal cells being taller
    than they are wide.
    """
    if width < 11 or height < 5:
        raise ValueError("plot too small")
    if max_range_cm <= 0:
        raise ValueError("max_range_cm must be positive")
    grid = [[" "] * width for _ in range(height)]
    cx, cy = width // 2, height - 1
    # Range rings at 1/3, 2/3 and full range.
    for row in range(height):
        for col in range(width):
            dx = (col - cx) / cx
            dy = (cy - row) / (height - 1)
            r = (dx * dx + dy * dy) ** 0.5
            if dy >= 0 and any(abs(r - ring) < 0.045 for ring in (1 / 3, 2 / 3, 1.0)):
                grid[row][col] = "."
    for reading in valid_readings(readings):
        if reading.distance_cm > max_range_cm:
            continue
        x, y = reading.to_xy()
        col = round(cx + (x / max_range_cm) * cx)
        row = round(cy - (y / max_range_cm) * (height - 1))
        if 0 <= row < height and 0 <= col < width:
            grid[row][col] = "*"
    grid[cy][cx] = "S"  # sensor
    header = f"range 0-{max_range_cm:.0f} cm, S = sensor, * = echo"
    return header + "\n" + "\n".join("".join(row).rstrip() for row in grid)
