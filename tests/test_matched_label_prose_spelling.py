from fractions import Fraction as F
import json
import unittest
from unittest.mock import patch

from tools import E1224 as study


def word(role, locus, units, page='f1r'):
    return dict(role=role, locus=locus, word=tuple(units), page=page, group='f1', fold=0, token_index=0)


class MatchedLabelProseSpellingTests(unittest.TestCase):
    def test_exact_page_length_balance_and_no_selected_counterpart(self):
        rows = [word('LABEL', 'A', 'qok'), word('PROSE', 'B', 'qol'), word('PROSE', 'C', 'qot'),
                word('PROSE', 'D', 'qol', 'f1v'), word('LABEL', 'E', 'qoky')]
        for audit in (False, True):
            admitted, receipt = study.balance(rows, [], audit)
            self.assertEqual({r['locus']: r['weight'] for r in admitted}, {'A': F(1), 'B': F(1, 2), 'C': F(1, 2)})
            self.assertEqual({r['locus'] for r in receipt['excluded']}, {'D', 'E'})
            self.assertEqual(receipt['effective_words'], 1)
            self.assertEqual(receipt['effective_glyphs'], 1)

    def test_source_role_and_protected_page_are_checked(self):
        incidence = dict(source_id='ZL', token='qok', role='LABEL', physical_group='f1', page='f1r',
                         locus_type='L0', locus_id='f1r.1', token_index=0, complete_single_label=False)
        data = json.dumps(dict(token='qok', incidence=[incidence])).encode()
        with patch.dict(study.COUNTS, {'ZL': {'LABEL': 1, 'PROSE': 0}}):
            kept, excluded = study.project(data, 'ZL', {'f1': {'split': 'train', 'pages': ['f1r']}}, {'f1': 0}, False)
            self.assertEqual(kept, [])
            self.assertEqual(excluded[0]['reason'], 'NOT_SINGLE_TOKEN_LABEL')
            with self.assertRaises(AssertionError):
                study.project(data, 'ZL', {'f1': {'split': 'val', 'pages': ['f1r']}}, {'f1': 0}, True)

    def test_weighted_role_rows_are_normalized_and_unseen_roles_back_off(self):
        rows = [dict(word('LABEL', 'A', 'qok'), weight=F(1, 2)), dict(word('LABEL', 'B', 'qok'), weight=F(1, 2)),
                dict(word('PROSE', 'C', 'qol'), weight=F(1))]
        a, b = [study.fit(rows, audit) for audit in (False, True)]
        for role in ('COMMON', *study.ROLES):
            for left, right, rem in [('q', 'o', 1), ('p', 'y', 4)]:
                self.assertEqual(sum(a(role, left, right, rem, glyph) for glyph in study.base.UNITS), 1)
                for glyph in study.base.UNITS:
                    self.assertEqual(a(role, left, right, rem, glyph), b(role, left, right, rem, glyph))
                    if left == 'p':
                        self.assertEqual(a(role, left, right, rem, glyph), a('COMMON', left, right, rem, glyph))
        self.assertGreater(a('LABEL', 'q', 'o', 1, 'k'), a('PROSE', 'q', 'o', 1, 'k'))

    def test_predictive_events_use_same_prefix_length_and_score_units(self):
        word_units = tuple('qoky')
        expected = [('q', 'o', 2, 'k'), ('o', 'k', 1, 'y')]
        for audit in (False, True):
            self.assertEqual(study.events(word_units, audit), expected)
