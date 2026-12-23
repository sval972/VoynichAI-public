from fractions import Fraction
from itertools import product
from math import log2
import unittest

from tools import E1291 as study


class RepeatVariantTests(unittest.TestCase):
    def test_all_laws_against_exhaustive_rational_oracle(self):
        words = list(product(range(2), repeat=3))
        donors = [words[0], words[0], words[1], words[7]]
        base = {w: Fraction(i+1, 36) for i, w in enumerate(words)}

        def distance(a, b):
            return sum(x != y for x, y in zip(a, b))

        def masses(d):
            return base[d], sum(p for w, p in base.items() if distance(w, d) in (1, 2))

        flags = dict(exact={0}, variant={1, 2}, both={0, 1, 2}, base=set())
        for name, selected in flags.items():
            weights = {w: base[w]*(1+Fraction(sum(distance(w, d) in selected for d in donors), len(donors)))
                       for w in words}
            self.assertEqual(sum(p/sum(weights.values()) for p in weights.values()), 1)
            for word in words:
                expected = log2(float(weights[word]/sum(weights.values())/base[word]))
                for audit in (False, True):
                    got = study.laws(word, donors, masses, audit)
                    self.assertAlmostEqual(got['scores'][name], expected)
                    if word == words[0]:
                        self.assertEqual(got['observed'], [2, 1])

    def test_support_overlaps_only_across_different_donors(self):
        cases = [
            (dict(group='a'), tuple('aaa'), 'a', [], [tuple('aaa'), tuple('aao')]),
            (dict(group='b'), tuple('ooo'), 'o', [], [tuple('ooo'), tuple('aaa')]),
        ]
        self.assertEqual(study.matched_support(cases, lambda: None),
                         dict(exact=dict(targets=2, groups=2), variant=dict(targets=1, groups=1)))

    def test_frozen_primary_decision(self):
        pos = dict(both_exact=dict(mean=.03, low=.01, high=.04))
        neg = dict(both_exact=dict(mean=-.03, low=-.04, high=-.01))
        eq = dict(both_exact=dict(mean=0, low=-.01, high=.01))
        for choice, expected in ((pos, 'VARIANTS_ADD'), (neg, 'VARIANTS_HURT'), (eq, 'WITHIN_REPEAT_MARGIN')):
            self.assertEqual(study.decide(dict(ZL=choice, IT=choice)), expected)
        self.assertEqual(study.decide(dict(ZL=pos, IT=neg)), 'UNRESOLVED')
        self.assertEqual(study.decide({}), 'UNASSESSABLE_REPEAT_VARIANT_SUPPORT')


if __name__ == '__main__':
    unittest.main()
