import math
import unittest

import numpy as np

from tools import E1196 as explain


class InteriorGainTests(unittest.TestCase):
    def test_class_and_identity_can_have_opposite_signed_gains(self):
        shape = (3, 3, 3)
        full = np.broadcast_to([.25, .50, .25], shape)
        hybrid = np.broadcast_to([.25, .25, .50], shape)
        counts = np.zeros(shape, dtype=int)
        counts[0, 0, 0] = 3
        counts[0, 0, 1] = 1
        counts[0, 2, 2] = 2
        stable = np.array([True, True, False])
        result = explain.attribution(counts, full, hybrid, stable, False)
        explain.base.near(result, explain.attribution(counts, full, hybrid, stable, True))
        self.assertEqual(result['counts']['stable_context_stable_output'], 4)
        self.assertAlmostEqual(result['components']['stable_context_stable_output']['membership'], 4 * math.log2(1.5))
        self.assertLess(result['components']['stable_context_stable_output']['identity'], 0)
        self.assertAlmostEqual(result['direct'], -1)

    def test_identity_zero_when_only_class_mass_changes(self):
        shape = (3, 3, 3)
        full = np.broadcast_to([.20, .40, .40], shape)
        hybrid = np.broadcast_to([.15, .30, .55], shape)
        stable = np.array([True, True, False])
        counts = np.ones(shape, dtype=int)
        result = explain.attribution(counts, full, hybrid, stable, True)
        for components in result['components'].values():
            self.assertAlmostEqual(components['identity'], 0)
        self.assertEqual(sum(result['counts'].values()), 27)

    def test_rejects_malformed_probability_rows(self):
        counts = np.ones((2, 2, 2), dtype=int)
        with self.assertRaises(AssertionError):
            explain.attribution(counts, counts, counts / 2, np.array([True, False]), False)
