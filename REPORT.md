# Report — ultrasonic-radar-scanner

Date: 2026-12-30
Track: electronics / embedded

## Objective

Build the full chain for a classic servo + HC-SR04 radar: firmware that
sweeps and reports `angle,distance_cm` over serial, and a Python host
that parses a sweep, cleans it up, clusters pings into obstacles and
draws an ASCII radar plot. Since I didn't have the hardware on the
bench for this one, the host also gets a simulated scanner so the
processing can be tested end to end offline.

## How it works

- Firmware (`firmware/ultrasonic_radar.ino`): SG90 servo on D9 steps
  0–180° in 3° steps, HC-SR04 (trig D7, echo D8) pings at each step,
  distance from echo pulse width, `-1` on timeout. Prints one CSV line
  per ping at 9600 baud.
- Parser: accepts those lines, skips the `#` banner and blank lines,
  collects malformed lines as errors instead of dying on the first one.
- Processing: drops no-echo/over-range readings, median-smooths over a
  3-ping window, then clusters by angle gap (≤8°) and distance jump
  (≤25 cm). Clusters under 2 pings are treated as noise.
- Simulator: three obstacles (85 cm @ 35°, 140 cm @ 90°, 55 cm @ 150°)
  with ±2 cm noise and a 5% miss rate, seeded for reproducibility.
- Renderer: ASCII half-disc with range rings, sensor marked `S`.

## Tests actually run

`python3 -m unittest discover -s tests -v` on 2026-12-30:
**15 tests, all passed** (`Ran 15 tests ... OK`).

Coverage includes: reading validation and polar→Cartesian conversion,
parser good/bad/comment lines, median smoothing killing a 300 cm spike,
clustering splitting on a distance jump, singleton/no-echo dropping,
simulator determinism, the simulated scene producing exactly 3
clusters with the nearest under 65 cm, empty scene = all no-echo,
ASCII plot containing sensor + echo markers, and the CLI `--simulate`
path end to end.

Sample CLI run (`python3 -m radar.cli --simulate --seed 42`) is in the
README; it found the 3 scene obstacles at 83/139/54 cm closest range.

## Honest limitations

- **Firmware is not hardware-validated.** It compiles in my head, not
  on a bench. Servo settle time (60 ms) and echo timeout (30 ms) are
  datasheet guesses; cheap SG90s jitter and HC-SR04s have quirks.
- The simulator models the beam as a ray; a real HC-SR04 beam is ~15°
  wide, so real clusters will be wider and edges softer.
- No live serial mode yet — input is a file, stdin, or the simulator.
- Temperature compensation for speed of sound is ignored (small effect,
  but a real one).

## Next steps

1. Flash the firmware, capture a real sweep, compare against a tape
   measure at a few angles.
2. Add a `--serial` mode (pyserial) with a live-updating plot.
3. Try the same host code on an ESP32 build later.
