from fractions import Fraction
from itertools import permutations
import unittest

from tools import E1209 as study


class InventoryRepeatTests(unittest.TestCase):
    def test_exact_references_match_exhaustive_allocations(self):
        a, b, c = ('a', 'q', 'i'), ('a', 'o', 'i'), ('d', 'o', 'r')
        words = [a, c, a, b, c]
        endpoints = [(w[0], w[-1]) for w in words]
        labeled = [[words[i] for i in order] for order in permutations(range(len(words)))]
        fixed = [p for p in labeled if [(w[0], w[-1]) for w in p] == endpoints]
        expected = study.reference(words, False)
        self.assertEqual(expected, study.reference(words, True))
        for lag, label in enumerate(study.LAGS, 1):
            for name, choices in (('inventory', labeled), ('endpoint', fixed)):
                repeats = sum(sum(p[i] == p[i - lag] for i in range(2, len(p))) for p in choices)
                self.assertEqual(expected[label][name], Fraction(repeats, len(choices)))

    def test_deterministic_cases_are_preserved(self):
        a, b = ('a', 'q', 'i'), ('a', 'o', 'i')
        cases = ([a, a], [a, a, a], [a, b, b])
        expected = [(0, 0, 0), (1, 1, 0), (1, Fraction(1, 3), 1)]
        for words, e in zip(cases, expected):
            r = study.reference(words, True)['near']
            self.assertEqual((r['observed'], r['endpoint'], r['mutable']), e)

    def test_order_decision_requires_both_witnesses(self):
        excess = dict(combined=dict(mean=.02, low=.01, high=.03))
        within = dict(combined=dict(mean=0., low=-.005, high=.006))
        self.assertEqual(study.decision(dict(ZL=excess, IT=excess)), 'EXCESS_AFTER_ENDPOINTS')
        self.assertEqual(study.decision(dict(ZL=within, IT=within)), 'WITHIN_MARGIN')
        self.assertEqual(study.decision(dict(ZL=excess, IT=within)), 'UNRESOLVED')
