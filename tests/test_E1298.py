from itertools import product
from math import fsum, log2
import unittest

import numpy as np

from tools import E1298 as study


class EarlierPageEdgeTests(unittest.TestCase):
    def test_probability_paths_match_scalar_exhaustive_oracle(self):
        rng = np.random.default_rng(1298)
        full = rng.dirichlet([1, 3, 2], size=(4, 4))
        age3 = rng.dirichlet([3, 2, 1], size=(3, 3))
        hazard = rng.uniform(.15, .65, size=(4, 4, 3))
        model = (None, full, {3: age3}, hazard)
        for n in (3, 4, 5):
            donor = tuple(i % 3 for i in range(n))
            for context in (0, 2):
                sums = dict.fromkeys((*study.EVENTS, None), 0.)
                for w in product(range(3), repeat=n):
                    history = (context, 3, *w)
                    p = 1.
                    for age in range(1, n+1):
                        cell = history[age-1:age+2]
                        e = (age3 if age == 3 else full)[cell]
                        h = 1. if age == 5 else hazard[cell]
                        p *= e * (h if age == n else 1-h)
                    changes = tuple(i for i in range(n) if w[i] != donor[i])
                    key = {(): 'exact', (0,): 'first', (n-1,): 'last'}.get(changes)
                    sums[key] += p
                z = fsum(sums.values())
                weights = tuple(study.mass.factors(model, n, 5))
                for audit in (False, True):
                    scales = study.length_scales(weights, context, audit)
                    self.assertAlmostEqual(float(np.prod(scales)), z)
                    got = study.edge_masses(donor, context, weights, scales, audit)
                    np.testing.assert_allclose(got, [sums[k]/z for k in study.EVENTS], rtol=1e-13)

    def test_weighted_scores_keep_exact_and_other_targets(self):
        donors = [tuple(s) for s in ('aaa', 'aaa', 'oaa', 'aao', 'ooo')]
        target = tuple('aaa')
        expected = {'exact': 2, 'first': 1, 'last': 1}
        a, b = [study.score(target, donors, lambda _: (.1, .2, .3), audit) for audit in (False, True)]
        study.base.near(a, b, 'owned edge probabilities')
        self.assertEqual(a['observed'], expected)
        self.assertAlmostEqual(a['logs']['first'], log2(8/6.5))
        self.assertAlmostEqual(a['logs']['last'], log2(8/7))
        support = study.support([(dict(group='g'), target, 'a', [], donors)], False, lambda: None)
        self.assertTrue(all(v == dict(targets=1, groups=1) for v in support.values()))

    def test_direction_decision(self):
        self.assertEqual(study.decide({}), 'UNASSESSABLE_EDGE_VARIANT_SUPPORT')
        for vals, label in (((.03, .01, .05), 'FIRST_ADVANTAGE'),
                            ((-.03, -.05, -.01), 'LAST_ADVANTAGE'),
                            ((0, -.01, .01), 'WITHIN_EDGE_MARGIN')):
            row = dict(first_last=dict(zip(('mean', 'low', 'high'), vals)))
            self.assertEqual(study.decide(dict(ZL=row, IT=row)), label)


if __name__ == '__main__':
    unittest.main()
