from __future__ import annotations

from .models import Reading


class ParseError(ValueError):
    pass


def parse_line(line: str) -> Reading | None:
    """Parse one firmware line: ``angle,distance_cm``.

    Blank lines and ``#`` comments (firmware banner) return None.
    Anything else malformed raises ParseError so bad wiring / baud
    mismatch shows up instead of silently producing a blank radar.
    """
    text = line.strip()
    if not text or text.startswith("#"):
        return None
    parts = text.split(",")
    if len(parts) != 2:
        raise ParseError(f"expected 'angle,distance', got {line!r}")
    try:
        angle = float(parts[0])
        distance = float(parts[1])
    except ValueError as exc:
        raise ParseError(f"non-numeric field in {line!r}") from exc
    try:
        return Reading(angle, distance)
    except ValueError as exc:
        raise ParseError(str(exc)) from exc


def parse_lines(lines) -> tuple[list[Reading], list[str]]:
    """Parse a whole sweep, collecting errors instead of dying on one line."""
    readings: list[Reading] = []
    errors: list[str] = []
    for line in lines:
        try:
            reading = parse_line(line)
        except ParseError as exc:
            errors.append(str(exc))
            continue
        if reading is not None:
            readings.append(reading)
    return readings, errors
