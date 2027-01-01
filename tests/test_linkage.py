"""Run with python3 -m unittest discover -s tests. No Blender required."""
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/blender-linkage/scripts'))
from linkage import solve


class LinkageTests(unittest.TestCase):
    def test_endpoint_and_rigidity(self):
        for radius, length in [(.55, 2.06), (1, 1.001), (3, 20)]:
            for i in range(721):
                angle = math.tau * i / 360
                x, z, h, tilt = solve(angle, radius, length)
                self.assertAlmostEqual(x + length * math.sin(tilt), 0)
                self.assertAlmostEqual(z + length * math.cos(tilt), h)
                self.assertAlmostEqual(math.hypot(x, z), radius)
                self.assertLessEqual(abs(h-length), radius+1e-10)

    def test_phase_to_world(self):
        for axis in (0, math.tau/3, 2*math.tau/3):
            x, z, _, _ = solve(.6-axis, 1, 3)
            self.assertAlmostEqual(x*math.cos(axis)+z*math.sin(axis), math.sin(.6))
            self.assertAlmostEqual(z*math.cos(axis)-x*math.sin(axis), math.cos(.6))

    def test_loop(self):
        for a, b in zip(solve(.8, 1, 3), solve(.8 + math.tau, 1, 3)):
            self.assertAlmostEqual(a, b)

    def test_invalid_inputs(self):
        for args in [(0, 1, 1), (0, -1, 3), (0, 0, 1), (math.nan, 1, 2), (1, 2, math.inf)]:
            with self.assertRaises(ValueError):
                solve(*args)
