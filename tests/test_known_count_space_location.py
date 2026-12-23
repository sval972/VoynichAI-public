import itertools
import math
import unittest

import numpy as np

from tools import E1225 as study


class KnownCountSpaceLocationTests(unittest.TestCase):
    def exhaustive(self, cont, stop, k):
        n, models, cap = cont.shape
        paths = []
        for cuts in itertools.combinations(range(1, n), k-1):
            ends = cuts + (n,)
            lengths = [b-a for a, b in zip((0,)+cuts, ends)]
            if max(lengths) > cap:
                continue
            p = np.ones(models)
            age = 0
            for i in range(n):
                ending = i+1 in ends
                p *= (stop if ending else cont)[i, :, age]
                age = 0 if ending else age+1
            paths.append((cuts, np.r_[1, p]))
        z = sum(p for _, p in paths)
        result = np.array([[sum(p for cuts, p in paths if (gap in cuts) == bool(event))/z
                            for event in (0, 1)] for gap in range(1, n)])
        return z, result.transpose(0, 2, 1) if n > 1 else np.zeros((0, models+1, 2))

    def test_both_lattices_match_exhaustive_segmentations_with_caps(self):
        rng = np.random.default_rng(1225)
        for n, k, cap in [(1, 1, 1), (3, 1, 3), (4, 2, 2), (6, 3, 4), (5, 5, 3), (8, 3, 3)]:
            cont, stop = [rng.uniform(.01, .9, size=(n, 2, cap)) for _ in range(2)]
            cont[:, :, -1] = 0
            marginal, gaps = self.exhaustive(cont, stop, k)
            for audit in (False, True):
                log_z, log_q = study.probabilities(cont, stop, k, audit)
                np.testing.assert_allclose(2**log_z, marginal, rtol=1e-13, atol=1e-15)
                np.testing.assert_allclose(2**log_q, gaps, rtol=1e-13, atol=1e-15)

    def test_stability_when_every_path_is_smaller_than_a_float(self):
        n, k, cap = 20, 4, 8
        cont = np.full((n, 1, cap), 1e-120)
        cont[:, :, -1] = 0
        stop = np.full_like(cont, 1e-120)
        for audit in (False, True):
            z, q = study.probabilities(cont, stop, k, audit)
            self.assertAlmostEqual(z[1] - z[0], n * math.log2(1e-120), places=8)
            np.testing.assert_allclose(q[:, 0], q[:, 1], rtol=0, atol=1e-10)

    def test_true_gap_score_and_mask_probability_are_distinct(self):
        n, k, cap = 4, 2, 4
        cont = stop = np.full((n, 2, cap), .5)
        cont = cont.copy()
        cont[:, :, -1] = 0
        z, q = study.probabilities(cont, stop, k, True)
        events = [(None, 1, False), (None, 2, True), (None, 1, False), (None, 2, True)]
        old = dict(hidden=[0, *z[1:]], mask=[0, *(-4-z[1:])])
        aged = dict(glyph_bits=[0, -2, -2], stop_bits=-2)
        scores = study.read_score(events, cont, stop, q, z, old, aged)
        self.assertEqual(scores['cut_mask'], [0, 1, 0])
        np.testing.assert_allclose(scores['cut_scores'], math.log2(1/3))
        np.testing.assert_allclose(scores['noncut_scores'], 2*math.log2(2/3))
        self.assertNotAlmostEqual(scores['mask'][1], scores['cut_scores'][1]+scores['noncut_scores'][1])
