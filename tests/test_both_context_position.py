import unittest

import numpy as np

from tools import E1221 as study


class BothContextPositionTests(unittest.TestCase):
    def test_reflection_swaps_sides_and_clocks(self):
        for length in range(1, 16):
            word = tuple(study.base.UNITS[:length])
            events = list(study.positions([word], False))
            self.assertEqual(events, list(study.positions([word], True)))
            reflection = list(study.positions([word[::-1]], True))
            self.assertEqual(reflection, [(r, l, c, e, s) for l, r, c, s, e in reversed(events)])
            expected = sum(study.edge.matched.eligible(i, length+1-i) for i in range(1, length+1))
            self.assertEqual(len(events), expected)

    def test_side_counts_and_position_counts_match_in_both_fits(self):
        events = [(0, 1, 0, 0, 1), (1, 2, 1, 1, 0), (0, 1, 0, 2, 2)]
        a = study.fit(events, False, n=2)
        b = study.fit(events, True, n=2)
        for x, y in zip(a, b, strict=True):
            np.testing.assert_array_equal(x, y)
        np.testing.assert_array_equal(a[3].sum(axis=1), a[4].sum(axis=1))
        self.assertEqual(int(a[3][0].sum()), 3)

    def test_normalized_unseen_pair_and_score_arithmetic(self):
        model = study.fit([(0, 0, 0, 0, 1), (1, 0, 1, 1, 0)], False, n=2)
        probs = []
        for glyph in range(2):
            event = (3, 3, glyph, 0, 1)
            a = study.log_scores(event, model, False)
            b = study.log_scores(event, model, True)
            np.testing.assert_allclose(a, b, atol=1e-13, rtol=0)
            probs.append(2**a)
        self.assertTrue(np.all(np.asarray(probs) > 0))
        np.testing.assert_allclose(np.sum(probs, axis=0), np.ones(3), atol=1e-14, rtol=0)

    def test_joint_positive_equivalence_and_uncertainty_are_distinct(self):
        positive = dict(mean=.02, low=.01, high=.03)
        equal = dict(mean=.001, low=-.002, high=.004)
        unclear = dict(mean=.01, low=-.01, high=.03)
        for start, end, expected in [(positive, positive, 'BOTH_POSITION'), (equal, positive, 'END_POSITION'),
                                     (equal, equal, 'EQUIVALENT'), (equal, unclear, 'UNRESOLVED')]:
            view = dict(start_minus_pooled=start, end_minus_pooled=end)
            self.assertEqual(study.decide({'ZL': view, 'IT': view}), expected)
