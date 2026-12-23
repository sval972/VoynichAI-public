"""Owned controls for same-page and common mixture weights."""

from fractions import Fraction
import json
import unittest

from tests.test_crossline_second_glyph import fixture
from tools import E1269 as study


def source(groups, no_page_donor=False):
    geometry, frame, split, folds = fixture(groups)
    for row in frame:
        flag = int(row['group'][1:]) % 2
        row['line'] = 'ae oy' if flag else 'ao or'
    if no_page_donor:
        frame = [r for r in frame if not (r['group'] == 'f100' and r['source_index'] > 2)]
    result, cases = study.prior.prepare(geometry, frame, split, folds, False)
    study.prior.evaluate(result, cases, False, lambda: None, 0)
    return {'results': dict.fromkeys(study.base.VIEWS, result)}, split, folds


class PageSpecificMixTests(unittest.TestCase):
    def test_common_rate_counts_singleton_donor_and_excludes_own_fold(self):
        ledger = [dict(fold=0, flag=True, target=None), dict(fold=0, flag=False, target='o'),
                  dict(fold=1, flag=False, target='a')]
        self.assertEqual(study.rates(ledger, False), study.rates(ledger, True))
        self.assertEqual(study.rates(ledger, True), [0, Fraction(1, 2), *([Fraction(1, 3)]*3)])
        ledger[0]['flag'] = False
        self.assertEqual(study.rates(ledger, False)[0], 0)

    def test_mixture_endpoints_and_exact_normalization(self):
        a, b = [Fraction(3, 4), Fraction(1, 4)], [Fraction(1, 4), Fraction(3, 4)]
        for audit in (False, True):
            self.assertEqual(study.mix(a, b, Fraction(0), audit), a)
            self.assertEqual(study.mix(a, b, Fraction(1), audit), b)
            self.assertEqual(study.mix(a, b, Fraction(2, 3), audit), [Fraction(5, 12), Fraction(7, 12)])

    def test_no_page_donor_retained_but_not_scored(self):
        payload, split, folds = source(16, no_page_donor=True)
        result, _ = study.prepare(payload['results']['ZL_EVA'], split, folds, True, lambda: None)
        self.assertEqual(result['no_page_donor'], ['f100r.2'])
        self.assertEqual(result['support']['verified_original_vectors'], 151)
        self.assertEqual(result['support']['targets'], 150)

    def test_changed_archived_vector_refused(self):
        payload, split, folds = source(6)
        result = payload['results']['ZL_EVA']
        result['scored'][0]['vectors']['page'][0] = '0'
        with self.assertRaises(AssertionError):
            study.prepare(result, split, folds, False, lambda: None)

    def verify_pipeline(self, groups, outcome, primary):
        payload, split, folds = source(groups)
        p, a = [study.run(payload, split, folds, audit, lambda: None) for audit in (False, True)]
        self.assertEqual((p['outcome'], p['primary']), (outcome, primary))
        study.base.near(a, json.loads(json.dumps(p)))
        p_receipt = study.receipt(p, False, 'owned', {'owned-producer': 'digest'}, 0.)
        a_receipt = study.receipt(a, True, 'owned', {'owned-auditor': 'digest'}, 0.)
        self.assertEqual(p_receipt['status'], 'COMPLETE')
        self.assertEqual(a_receipt['status'], 'AUDIT_PASS')
        for key in ('outcome', 'primary', 'support', 'summaries'):
            study.base.near(a_receipt[key], json.loads(json.dumps(p_receipt))[key])
        return p

    def test_page_signal_wins_positive_control(self):
        self.verify_pipeline(16, 'PAGE_MIX_ADVANTAGE', 'PAGE_OVER_MIX_RIVAL')

    def test_support_failure_emits_no_aggregate_scores(self):
        p = self.verify_pipeline(6, 'UNASSESSABLE_MIX_SUPPORT', 'NOT_SCORED')
        self.assertFalse(p['summaries'])
        self.assertTrue(all('scored' not in r for r in p['results'].values()))
