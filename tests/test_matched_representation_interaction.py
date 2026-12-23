import unittest

import numpy as np

from tools import E1195 as matched


class MatchedRepresentationTests(unittest.TestCase):
    def test_compound_and_literal_share_exact_target_positions(self):
        word = 'qochodai'
        expected = [(6, ('o', 'd', 'a')), (7, ('d', 'a', 'i'))]
        for audit in (False, True):
            for units in (word, matched.base.segment(word, audit)):
                triples = matched.word_triples(units, audit)
                self.assertEqual([item for item in triples if set(item[1]) <= set(matched.SHARED)], expected)

    def test_does_not_supply_first_word_or_move_spaces(self):
        row = dict(source_index=0, locus='f1r.1', page='f1r', group='f1', fold=0, line='qodai qochodai ai')
        rows, excluded = matched.project([row], False)
        self.assertEqual((rows, excluded), matched.project([row], True))
        self.assertEqual(len(rows[0]['common']), 2)
        self.assertTrue(all(item[0] == 1 for item in rows[0]['common']))
        row['line'] = 'qodai qochodai u'
        self.assertFalse(matched.project([row], False)[0])

    def test_fit_normalizes_over_shared_output_alphabet(self):
        row = dict(source_index=0, locus='f1r.1', page='f1r', group='f1', fold=0, line='qodai qochodai ai')
        rows = matched.project([row], False)[0]
        for name in matched.ALPHABETS:
            counts, tables = matched.fit(rows, name, False)
            independent_counts, independent_tables = matched.fit(rows, name, True)
            self.assertEqual(counts, independent_counts)
            np.testing.assert_allclose(tables.sum(axis=3), 1, atol=1e-14)
            np.testing.assert_allclose(tables, independent_tables, atol=1e-10)
            self.assertTrue(set(matched.SHARED).isdisjoint(matched.COMPOUND_LETTERS))
