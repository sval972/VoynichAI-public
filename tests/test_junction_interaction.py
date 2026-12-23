from collections import Counter
from fractions import Fraction
from itertools import product
import unittest

from tools import E1266 as study


def fixture():
    patterns = ('aoa aea', 'aea aia', 'aia aoa')
    return [dict(source_index=i, locus=f'f{i+20}r.1', page=f'f{i+20}r', group=f'f{i+20}', fold=i % 5,
                 line=f'o {patterns[i%3]} t') for i in range(36)]


class TestJunctionInteraction(unittest.TestCase):
    def test_exact_joint_and_product_marginals(self):
        lines = [dict(fold=1, words=tuple(map(tuple, ('aoa', 'aea')))),
                 dict(fold=2, words=tuple(map(tuple, ('aea', 'aia'))))]
        table = study.fit(lines, False)[0]
        self.assertEqual(table, study.fit(lines, True)[0])
        values = {}
        for a, b in product(study.base.UNITS, repeat=2):
            key = 'a', 'a', a, b
            p = study.factors(key, table, False)
            self.assertEqual(p, study.factors(key, table, True))
            values[a, b] = p
        for glyph in study.base.UNITS:
            for side in (0, 1):
                entries = [mass for pair, mass in values.items() if pair[side] == glyph]
                self.assertEqual(sum(x for x, _ in entries), sum(y for _, y in entries))
        self.assertEqual(sum(x for x, _ in values.values()), 1)

    def test_short_and_unseen_junction(self):
        table = tuple(Counter() for _ in range(4))
        words = tuple(map(tuple, ('o', 'aoa', 'aea', 'y')))
        self.assertEqual(study.junctions(words), [('a', 'a', 'o', 'e')])
        chance = Fraction(1, study.V**2)
        self.assertEqual(study.weights(words, table, False, {}), (chance, chance))
        self.assertEqual(study.weights(tuple(map(tuple, ('o', 'aoa', 'y'))), table, True, {}), (1, 1))

    def test_exact_fold_exclusion(self):
        a = ('a', 'a', 'o', 'e')
        b = ('a', 'a', 'e', 'i')
        lines = [dict(fold=0, words=tuple(map(tuple, ('aoa', 'aea')))),
                 dict(fold=1, words=tuple(map(tuple, ('aea', 'aia'))))]
        tables = study.fit(lines, True)
        self.assertEqual(tables[0][0], Counter({b: 1}))
        self.assertEqual(tables[1][0], Counter({a: 1}))

    def test_shortfall_preserves_receipt(self):
        result = study.run(True, lambda _: fixture()[:6], lambda: None)
        self.assertEqual(result['outcome'], 'UNASSESSABLE_JUNCTION_SUPPORT')
        self.assertEqual(study.receipt(result, True, {}, [], 0.)['summaries'], {})


if __name__ == '__main__':
    unittest.main()
