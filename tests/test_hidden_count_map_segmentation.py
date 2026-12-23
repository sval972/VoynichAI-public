import itertools
import math
import unittest

import numpy as np

from tools import E1227 as study


class HiddenCountMapSegmentationTests(unittest.TestCase):
    def test_two_lattices_match_exhaustive_mask_totals_and_top_two(self):
        rng = np.random.default_rng(1227)
        for n, cap in [(2, 1), (5, 2), (6, 3), (8, 8)]:
            cont, stop = [rng.uniform(.01, .9, (n, cap)) for _ in range(2)]
            cont[:, -1] = 0
            masks = {}
            for k in range(1, n+1):
                rows = []
                for cuts in itertools.combinations(range(1, n), k-1):
                    boundaries = [0, *cuts, n]
                    if max(b-a for a, b in zip(boundaries, boundaries[1:])) > cap:
                        continue
                    mass = 1
                    for a, b in zip(boundaries, boundaries[1:]):
                        mass *= math.prod(cont[i, i-a] for i in range(a, b-1)) * stop[b-1, b-a-1]
                    rows.append((mass, cuts))
                masks[k] = sorted(rows, reverse=True)
            supported = [k for k in range(2, n+1) if masks[k]]
            p_count = {k: k/sum(supported) for k in supported}
            log_counts = [math.log2(p_count[k]) if k in p_count else None for k in range(2, n+1)]
            ranked = sorted([(mass*p_count[k]/sum(p for p, _ in masks[k]), cuts)
                             for k in supported for mass, cuts in masks[k]], reverse=True)
            for audit in (False, True):
                segments = study.segment_weights(cont, stop, audit)
                decoded, total = study.decode(segments, log_counts, audit)
                np.testing.assert_allclose(np.exp(total[1:]), [sum(p for p, _ in masks[k]) for k in range(1, n+1)],
                                           atol=1e-13, rtol=1e-13)
                self.assertEqual(decoded['cuts'], list(ranked[0][1]))
                self.assertFalse(decoded['tied'])
                self.assertAlmostEqual(2**decoded['log_top'], ranked[0][0], places=13)
                if len(ranked) > 1:
                    self.assertAlmostEqual(2**decoded['log_runner'], ranked[1][0], places=13)
                else:
                    self.assertIsNone(decoded['log_runner'])

    def test_ties_within_and_across_counts_abstain(self):
        segments = np.zeros((3, 3))
        for counts in ([math.log2(.9), math.log2(.1)], [math.log2(2/3), math.log2(1/3)]):
            for audit in (False, True):
                result, _ = study.decode(segments, counts, audit)
                self.assertTrue(result['tied'])
                self.assertIsNone(result['cuts'])
                self.assertAlmostEqual(result['log_top'], result['log_runner'], places=12)

    def test_correct_mask_and_count_scoring(self):
        cont = np.full((4, 2), .5)
        stop = np.full_like(cont, .5)
        cont[:, -1] = 0
        for audit in (False, True):
            segments = study.segment_weights(cont, stop, audit)
            result, total = study.decode(segments, [math.log2(.9), math.log2(.09), math.log2(.01)], audit)
            self.assertEqual(result['cuts'], [2])
            scored = study.score_mask(result, [2], segments, total,
                                      dict(within_count=0., count=math.log2(.9), mask=math.log2(.9)))
            self.assertTrue(scored['exact'] and scored['count_exact'])
            self.assertEqual((scored['false_cuts'], scored['missed_cuts']), (0, 0))
