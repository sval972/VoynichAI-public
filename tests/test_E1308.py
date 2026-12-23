import unittest

import numpy as np

from tools import E1308 as study


class RouteTests(unittest.TestCase):
    def test_dual_requires_both_distinct_intermediate_spellings(self):
        donor = (0, 0, 0)
        available = ((1,), (1,), ())
        words = [(1, 1, 0), (1, 0, 1), (0, 1, 1), (2, 1, 0)]
        for audit in (False, True):
            self.assertEqual(study.dual_flags(words, donor, available, audit), [True, False, False, False])
        self.assertEqual(study.candidate_counts(available, 3), (7, 1))

    def test_uniform_conditional_probability_and_no_dual_case(self):
        weights = [np.ones((4, 4, 3)) for _ in range(3)]
        for audit in (False, True):
            for available, counts, p in [(((1,), (1,), ()), (7, 1), 1/7),
                                          (((1,), (), ()), (4, 0), 0)]:
                self.assertAlmostEqual(study.probability((0, 0, 0), available, 2, weights,
                                                          [1]*3, counts, audit), p)

    def test_nonuniform_relative_mass(self):
        weights = [np.ones((4, 4, 3)) for _ in range(3)]
        weights[0][:, :, 1] = 2
        for audit in (False, True):
            self.assertAlmostEqual(study.probability((0, 0, 0), ((1,), (1,), ()), 2, weights,
                                                      [2, 3, 4], (7, 1), audit), 2/11)

    def test_additive_rule_must_beat_both(self):
        record = lambda mean: dict(mean=mean, low=mean-.005, high=mean+.005)
        gains = dict(additive_single=record(.05), additive_saturated=record(.02),
                     single_saturated=record(-.03))
        self.assertEqual(study.decide(dict(ZL=gains, IT=gains)), 'ADDITIVE_ROUTE_ADVANTAGE')
        small = dict(gains, additive_saturated=record(.01), single_saturated=record(-.04))
        self.assertEqual(study.decide(dict(ZL=gains, IT=small)), 'UNRESOLVED')


if __name__ == '__main__':
    unittest.main()
