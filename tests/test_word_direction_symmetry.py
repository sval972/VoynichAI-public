from fractions import Fraction
import unittest

from tests.test_word_interior_clocks import fixture
from tools import E1263 as study


class TestWordDirectionSymmetry(unittest.TestCase):
    def test_symmetric_equivalence_and_directional_nonidentity(self):
        forms = [tuple('saoaeat'), tuple('saeaoat')]
        words = [(0, tuple(w)) for w in ('saoaeat', 'oae', 'ea', 'oa', 'at', 'aoa')]
        left = study.ordering.fit(words, False)[1]
        right = study.ordering.fit([(i, w[::-1]) for i, w in words], True)[1]
        a = study.probabilities(forms, (left, right), False)
        b = study.probabilities(forms, (left, right), True)
        self.assertEqual(a, b)
        self.assertNotEqual(a[0], a[1])
        self.assertTrue(all(sum(v) == 1 for v in a))
        for table, candidates in ((left, forms), (right, [w[::-1] for w in forms])):
            full = [study.score_products(w, table, True)[1][1] for w in candidates]
            self.assertEqual(study.normalize(full), a[2])

    def test_missing_fixed_edge_refuses(self):
        forms = [tuple('aoaea'), tuple('aeaoa')]
        with self.assertRaises(AssertionError):
            study.probabilities(forms, ({}, {}), True)

    def test_unseen_triples_are_normalized_in_both_directions(self):
        forms = [tuple('saoaeat'), tuple('saeaoat')]
        self.assertEqual(study.probabilities(forms, ({}, {}), True), ([Fraction(1, 2)]*2,)*3)

    def test_support_stop_receipt_has_diagnostics_key(self):
        saved = fixture()
        saved['classes'] = saved['classes'][:1]
        saved['support']['eligible'] = sum(len(row['occurrences']) for row in saved['classes'])
        saved['support']['words'] = sum(len(row['occurrences']) for row in saved['classes']
                                        if row['status'] == 'VARIABLE')
        result = study.run(True, lambda _: saved, lambda: None)
        receipt = study.receipt(result, True, {}, [], 0.)
        self.assertEqual(receipt['outcome'], 'UNASSESSABLE_DIRECTION_SUPPORT')
        self.assertEqual(receipt['diagnostics'], {v: None for v in study.base.VIEWS})


if __name__ == '__main__':
    unittest.main()
