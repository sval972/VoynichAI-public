from collections import Counter
from fractions import Fraction
from itertools import permutations
import unittest
from unittest.mock import patch

from tools import E1264 as study


def fixture():
    return [dict(source_index=i, locus=f'f{i+20}r.1', page=f'f{i+20}r', group=f'f{i+20}', fold=i % 5,
                 line='o aoa aea t') for i in range(32)]


class TestLineInventoryOrder(unittest.TestCase):
    def test_distinct_orders_and_fixed_slots(self):
        words = tuple(map(tuple, ('e', 'aoa', 'aea', 'at', 'aoa', 'y')))
        brute = {(words[0], *inner, words[-1]) for inner in permutations(words[1:-1])
                 if list(map(study.slot, inner)) == list(map(study.slot, words[1:-1]))}
        self.assertEqual(len(brute), 3)
        for audit in (False, True):
            self.assertEqual(study.alternatives(words, audit), (3, sorted(brute)))
        with patch.object(study, 'CAP', 2):
            self.assertEqual(study.alternatives(words, False), (3, []))
            self.assertEqual(study.alternatives(words, True), (3, []))

    def test_symmetric_weights_average_the_two_directions(self):
        a, b = tuple('aoa'), tuple('aea')
        table = Counter({(a, b): 1})
        self.assertEqual(study.pair_products([a, b], table, False), (2, Fraction(3, 2)))
        self.assertEqual(study.pair_products([b, a], table, True), (1, Fraction(3, 2)))

    def test_folds_and_line_barriers(self):
        a, b, c, d = [(w,) for w in 'abcd']
        lines = [dict(words=(a,b), fold=0), dict(words=(c,d), fold=1)]
        direct = study.training(lines, False)
        self.assertEqual(direct, study.training(lines, True))
        self.assertEqual(direct[0], Counter({(c,d): 1}))
        self.assertEqual(direct[1], Counter({(a,b): 1}))
        self.assertNotIn((b,c), direct[2])

    def test_shortfall_preserves_support_and_receipt(self):
        result = study.run(False, lambda _: fixture()[:10], lambda: None)
        self.assertEqual(result['outcome'], 'UNASSESSABLE_LINE_ORDER_SUPPORT')
        self.assertTrue(all(r['support']['mutable'] == 10 and 'scored' not in r for r in result['results'].values()))
        self.assertEqual(study.receipt(result, True, {}, [], 0.)['summaries'], {})


if __name__ == '__main__':
    unittest.main()
