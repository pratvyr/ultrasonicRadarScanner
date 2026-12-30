# ultrasonic-radar-scanner

A servo sweeps an HC-SR04 ultrasonic sensor across 180 degrees, the
Arduino prints `angle,distance_cm` lines over serial, and the Python
host turns one sweep into an ASCII radar plot plus a list of obstacle
clusters. Built 2026-12-30 as part of my daily projects (I'm a 2nd-year
ECE student at DTU).

Honest status: the Python side is tested, including against a simulated
scanner. The firmware in `firmware/` is written from the datasheets and
is **not hardware-validated yet** — I haven't run it on a real servo +
HC-SR04, so settle times and timeouts still need bench tuning.

## Layout

- `firmware/ultrasonic_radar.ino` — Arduino sketch (servo on D9, trig D7, echo D8)
- `radar/parser.py` — parses serial lines, reports bad ones instead of crashing
- `radar/processing.py` — median smoothing, obstacle clustering, nearest obstacle
- `radar/simulator.py` — fake scene (3 obstacles, noise, missed echoes) for offline work
- `radar/render.py` — ASCII polar plot
- `radar/cli.py` — command-line entry point
- `tests/test_radar.py` — unittest suite

## Run it

Python 3.10+, standard library only, nothing to install.

```bash
# simulated sweep, no hardware needed
python3 -m radar.cli --simulate --seed 42

# real sweep captured from serial into a file
python3 -m radar.cli --file sweep.csv

# or pipe it
cat sweep.csv | python3 -m radar.cli

# tests
python3 -m unittest discover -s tests -v
```

## Sample output (real run, simulated scene, seed 42)

```
simulated sweep: 61 pings (seed 42)
echoes: 24/61 pings
range 0-200 cm, S = sensor, * = echo
                     ...................
                ........             ........
             .....                         .....
          .....                               .....
        ....                **                   ....
      ....             *.***..****.**.             ....
     ...           .......         .......           ...
    ...         .....                   .....         ...
  ....        ....                         ....        ....
  ..         ...                             ...         ..
 ...        ...          ...........   *      ...        ...
...        ...        .....       ..... *      ...        ...
..        ...        ...             ...**      ...        ..
..        ..        ...*              ...        ..        ..
..       ...       ...                 ...       ...       ..
..       ...       ...        S        ...       ...       ..
obstacle near 33 deg, closest 83 cm, 7 pings over 21 deg
obstacle near 91 deg, closest 139 cm, 12 pings over 36 deg
obstacle near 150 deg, closest 54 cm, 5 pings over 12 deg
nearest: 54 cm at 150 deg
```

The three clusters match the three obstacles in the simulated scene
(85 cm at 35°, 140 cm at 90°, 55 cm at 150°), which is the main sanity
check that the clustering works.

## How clustering works

Echoes are sorted by angle, median-smoothed over 3 pings (kills single
spikes), then grouped: a new obstacle starts when the angle gap is too
big (no-echo stretch) or the distance jumps by more than 25 cm (beam
moved off one object onto the wall behind it). Lone pings are dropped
as noise.

## Limitations

- Firmware not tested on hardware yet (see above).
- HC-SR04 beam is wide (~15°), so angles are fuzzy in real life; the
  simulator pretends the beam is a ray.
- One sweep at a time; no live serial reading or animation yet.
