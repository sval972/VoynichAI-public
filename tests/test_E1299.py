from fractions import Fraction
from itertools import product
from math import log2
import unittest

from tools import E1291 as combined, E1299 as study


class TwoChangeTests(unittest.TestCase):
    def test_normalized_laws_and_combined_regression(self):
        universe = list(product(range(2), repeat=3))
        donors = [universe[i] for i in (0, 0, 3, 7)]
        base = {w: Fraction(i+1, 36) for i, w in enumerate(universe)}

        def distance(a, b):
            return sum(x != y for x, y in zip(a, b))

        def probability(donor):
            return tuple(sum(p for w, p in base.items() if distance(w, donor) == n) for n in range(3))

        for model, names in study.TERMS.items():
            distances = {study.EVENTS.index(name) for name in names}
            weights = {w: p*(1+Fraction(sum(distance(w, d) in distances for d in donors), len(donors)))
                       for w, p in base.items()}
            normalizer = sum(weights.values())
            self.assertEqual(sum(p/normalizer for p in weights.values()), 1)
            for target in universe:
                for audit in (False, True):
                    result = study.laws(target, donors, probability, audit)
                    expected = log2(float(weights[target]/normalizer/base[target]))
                    self.assertAlmostEqual(result['scores'][model], expected)
                    old = combined.laws(target, donors, lambda d: (probability(d)[0], sum(probability(d)[1:])), audit)
                    for name in ('exact', 'both'):
                        self.assertAlmostEqual(result['scores'][name], old['scores'][name])

    def test_distinct_categories_have_support_on_same_target(self):
        cases = [(dict(group='g'), tuple('aaa'), 'a', [],
                  [tuple(s) for s in ('aaa', 'aao', 'aao', 'aoo', 'ooo')])]
        self.assertEqual(study.matched_support(cases, lambda: None),
                         {k: dict(targets=1, groups=1) for k in study.EVENTS})

    def test_joint_decision(self):
        self.assertEqual(study.decide({}), 'UNASSESSABLE_TWO_CHANGE_SUPPORT')
        for values, expected in (((.03, .01, .05), 'TWO_CHANGES_ADD'),
                                 ((-.03, -.05, -.01), 'TWO_CHANGES_HURT'),
                                 ((0., -.01, .01), 'WITHIN_SINGLE_CHANGE_MARGIN'),
                                 ((.02, -.01, .04), 'UNRESOLVED')):
            packet = dict(both_one=dict(zip(('mean', 'low', 'high'), values)))
            self.assertEqual(study.decide(dict(ZL=packet, IT=packet)), expected)


if __name__ == '__main__':
    unittest.main()
