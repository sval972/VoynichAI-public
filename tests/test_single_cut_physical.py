"""Owned checks for cut roles and exact source boundaries."""

import unittest

from tools import E1274 as study


class SingleCutTests(unittest.TestCase):
    def test_two_witness_projection_and_matched_controls(self):
        def row(line):
            return study.row_projection(dict(source_index=1, fold=0, line=line))

        left, right = row('ao e oar ae'), row('ao eoar ae')
        case = dict(extra='ZL_EVA', cut=3, span=[2, 6])
        result = study.panel(case, left, right)
        self.assertEqual((result['gap'], result['common_cut'], result['common_noncut']), (3, 2, 4))
        self.assertEqual(study.panel(dict(case, extra='IT_EVA'), right, left)['gap'], 3)
        with self.assertRaises(AssertionError):
            study.panel(case, right, left)
        with self.assertRaises(AssertionError):
            study.panel(case, left, row('ao eoar oo'))

    def test_redirects_are_refused(self):
        handler = study.NoRedirect()
        self.assertIsNone(handler.redirect_request(None, None, 302, '', {}, 'https://example.com'))
