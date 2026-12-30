import io
import unittest
from contextlib import redirect_stdout

from radar.cli import main
from radar.models import Reading
from radar.parser import ParseError, parse_line, parse_lines
from radar.processing import cluster_obstacles, median_smooth, nearest_obstacle
from radar.render import ascii_radar
from radar.simulator import SimObstacle, simulate_sweep


class TestReading(unittest.TestCase):
    def test_no_echo_and_overrange(self):
        self.assertFalse(Reading(90, -1).has_echo)
        self.assertFalse(Reading(90, 450).has_echo)
        self.assertTrue(Reading(90, 120).has_echo)

    def test_bad_angle_rejected(self):
        with self.assertRaises(ValueError):
            Reading(270, 50)

    def test_to_xy_ahead_is_positive_y(self):
        x, y = Reading(90, 100).to_xy()
        self.assertAlmostEqual(x, 0, places=6)
        self.assertAlmostEqual(y, 100, places=6)


class TestParser(unittest.TestCase):
    def test_parse_ok_comment_and_blank(self):
        self.assertEqual(parse_line("45,120.5"), Reading(45, 120.5))
        self.assertIsNone(parse_line("# banner"))
        self.assertIsNone(parse_line("  "))

    def test_parse_errors(self):
        for bad in ("45", "a,b", "999,10", "10,20,30"):
            with self.assertRaises(ParseError, msg=bad):
                parse_line(bad)

    def test_parse_lines_collects_errors(self):
        readings, errors = parse_lines(["0,50", "junk", "3,-1"])
        self.assertEqual(len(readings), 2)
        self.assertEqual(len(errors), 1)


class TestProcessing(unittest.TestCase):
    def test_median_smooth_kills_spike(self):
        readings = [Reading(a, d) for a, d in
                    [(0, 100), (3, 102), (6, 300), (9, 101), (12, 99)]]
        smoothed = median_smooth(readings)
        self.assertLess(smoothed[2].distance_cm, 110)

    def test_median_smooth_rejects_even_window(self):
        with self.assertRaises(ValueError):
            median_smooth([], window=2)

    def test_clustering_splits_on_distance_jump(self):
        readings = [Reading(a, 80) for a in (30, 33, 36)] + \
                   [Reading(a, 180) for a in (39, 42, 45)]
        clusters = cluster_obstacles(readings)
        self.assertEqual(len(clusters), 2)
        self.assertEqual(nearest_obstacle(clusters).min_distance_cm, 80)

    def test_clustering_drops_singletons_and_no_echo(self):
        readings = [Reading(10, 50), Reading(60, -1), Reading(120, 70)]
        self.assertEqual(cluster_obstacles(readings), [])
        self.assertIsNone(nearest_obstacle([]))


class TestSimulatorAndRender(unittest.TestCase):
    def test_simulator_is_deterministic(self):
        self.assertEqual(simulate_sweep(seed=7), simulate_sweep(seed=7))

    def test_simulator_finds_scene_obstacles(self):
        readings = simulate_sweep(seed=42)
        clusters = cluster_obstacles(median_smooth([r for r in readings if r.has_echo]))
        self.assertEqual(len(clusters), 3)
        nearest = nearest_obstacle(clusters)
        self.assertLess(nearest.min_distance_cm, 65)  # the 55 cm obstacle

    def test_simulator_empty_scene_all_no_echo(self):
        readings = simulate_sweep(scene=(), seed=1)
        self.assertTrue(all(not r.has_echo for r in readings))

    def test_ascii_radar_has_sensor_and_echo(self):
        plot = ascii_radar([Reading(90, 100), Reading(45, 80)])
        self.assertIn("S", plot)
        self.assertIn("*", plot)

    def test_cli_simulate_runs(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = main(["--simulate", "--seed", "42"])
        self.assertEqual(code, 0)
        self.assertIn("nearest:", out.getvalue())


if __name__ == "__main__":
    unittest.main()
