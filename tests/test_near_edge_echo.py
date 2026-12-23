from collections import Counter
from fractions import Fraction
from itertools import product
import unittest

from tools import E1267 as study


def fixture():
    return [dict(source_index=i, locus=f'f{i+20}r.1', page=f'f{i+20}r', group=f'f{i+20}', fold=i % 5,
                 line='oo aoa aea ee') for i in range(36)]


class TestNearEdgeEcho(unittest.TestCase):
    def test_exact_margins_and_diagonal_change(self):
        p = {'a': Fraction(1, 7), 'b': Fraction(2, 7), 'c': Fraction(4, 7)}
        q = {'a': Fraction(3, 8), 'b': Fraction(1, 8), 'c': Fraction(1, 2)}
        chance = sum(p[g]*q[g] for g in p)
        values = {(a, b): study.factors(a, b, p, q, chance, False) for a, b in product(p, repeat=2)}
        self.assertEqual(values, {(a, b): study.factors(a, b, p, q, chance, True)
                                  for a, b in product(p, repeat=2)})
        for model in range(3):
            for glyph in p:
                self.assertEqual(sum(values[glyph, b][model] for b in q), p[glyph])
                self.assertEqual(sum(values[a, glyph][model] for a in p), q[glyph])
        match = [sum(values[g, g][i] for g in p) for i in range(3)]
        self.assertGreater(match[0], match[2])
        self.assertLess(match[1], match[2])
        self.assertEqual(match[0]-match[2], match[2]-match[1])
        variance = sum(p[a]*q[b]*(int(a == b)-q[a]-p[b]+chance)**2 for a, b in values)
        self.assertEqual(match[0]-match[2], variance/2)

    def test_short_words_and_unseen_context(self):
        table = tuple(Counter() for _ in range(4))
        words = tuple(map(tuple, ('o', 'aoa', 'aea', 'y')))
        expected = Fraction(1, study.V**2)
        self.assertEqual(study.weights(words, table, True, ({}, {}))[2], expected)
        self.assertEqual(study.weights(tuple(map(tuple, ('o', 'aoa', 'y'))), table, True, ({}, {})), (1, 1, 1))

    def test_echo_prefers_given_inner_matches_in_toy_orders(self):
        table = tuple(Counter() for _ in range(4))
        original = tuple(map(tuple, ('oo', 'aoa', 'aea', 'ee')))
        alternative = tuple(map(tuple, ('oo', 'aea', 'aoa', 'ee')))
        a, b = (study.weights(words, table, False, ({}, {})) for words in (original, alternative))
        self.assertEqual(a[2], b[2])
        self.assertGreater(a[0], b[0])
        self.assertLess(a[1], b[1])

    def test_shortfall_receipt(self):
        result = study.run(False, lambda _: fixture()[:10], lambda: None)
        self.assertEqual(result['outcome'], 'UNASSESSABLE_ECHO_SUPPORT')
        self.assertEqual(study.receipt(result, True, {}, [], 0.)['summaries'], {})


if __name__ == '__main__':
    unittest.main()
