import unittest

import numpy as np

from tools import E1200 as history
from tools.E267_control_spec import toy_record


class HistoricalPositionTests(unittest.TestCase):
    def test_alignment_keeps_only_identical_triples_inside_shared_chunks(self):
        record = toy_record(['b', 'cdef'], [('x', 'yz')])
        expected = [(5, 6, ('c', 'd', 'e')), (6, 7, ('d', 'e', 'f'))]
        for audit in (False, True):
            self.assertEqual(history.aligned(record, audit), expected)

    def test_no_future_length_needed_and_unicode_is_literal(self):
        word = 'a\u0301bcd'
        expected = [(3, ('a', '\u0301', 'b')), (4, ('\u0301', 'b', 'c')), (5, ('b', 'c', 'd'))]
        self.assertEqual(history.triplets(word, False), expected)
        self.assertEqual(history.triplets(word, True), expected)
        self.assertEqual(history.triplets(word + 'e', False)[:3], expected)

    def test_shared_fitting_alphabet_and_identical_case_paths(self):
        word = 'abcabcabc'
        chars = {form: history.Counter(word) for form in history.FORMS}
        events = {form: history.Counter(history.triplets(word, False)) for form in history.FORMS}
        page = dict(chars=chars, events=events)
        mapping = history.alphabet([page])
        self.assertEqual(list(mapping), ['a', 'b', 'c'])
        counts = [history.cube([page], form, mapping) for form in history.FORMS]
        np.testing.assert_equal(*counts)
        tables = [history.fit(counts[i], bool(i)) for i in range(2)]
        np.testing.assert_allclose(*tables, atol=1e-10)
        first, second = [history.page_score(page, form, mapping, tables[i], bool(i)) for i, form in enumerate(history.FORMS)]
        history.base.near(first, second)
        self.assertEqual((first['glyphs'], first['targets'], first['other']), (9, 5, 0))

    def test_paired_draws_keep_shared_page_order(self):
        pages = [dict(group='A', gain_bits=1., glyphs=1), dict(group='B', gain_bits=-2., glyphs=1)]
        production = history.base.bootstrap(pages, 1200000)
        audit = history.base.reference_bootstrap(pages, 1200000)
        history.base.near(production, audit, 'bootstrap')
        self.assertAlmostEqual(production['summary']['mean'], -.5)
