"""Owned calibration, geometry and archive checks."""

import json
from math import log
import unittest

from tests.test_matched_cut_relocation import fixture
from tools import E1279 as study


class RelocationConfidenceTests(unittest.TestCase):
    def test_known_optimum_and_cap(self):
        for audit in (False, True):
            mid = study.calibrate([(1., .8), (-1., .2)], audit)
            self.assertAlmostEqual(mid['scale'], log(4))
            self.assertAlmostEqual(mid['derivative'], 0)
            self.assertEqual(study.calibrate([(1., 1.)], audit)['status'], 'UPPER_CAP')
            self.assertEqual(study.calibrate([(-1., 1.)], audit)['status'], 'LOWER_CAP')

    def test_swapping_labels_only_swaps_probabilities(self):
        for r in (-20., -1., 0., 1., 20.):
            a = study.prior.binary_score(1.4*r)
            b = study.prior.binary_score(-1.4*r)
            self.assertEqual(a, b[::-1])

    def test_line_and_group_weights(self):
        rows = [dict(group='a', margins={'word': [2]}),
                dict(group='a', margins={'word': [1, 3]}),
                dict(group='b', margins={'word': [4]})]
        weighted = study.weighted_margins(rows, 'word')
        self.assertEqual([w for _, w in weighted], [.25, .125, .125, .5])

    def pipeline(self, n):
        owned = fixture(n)
        read, budget, expected = lambda _: owned, lambda: None, (n, 0, 0)
        old = study.prior.run(False, read, budget, expected)
        p, a = [study.run(audit, read, old, budget, expected) for audit in (False, True)]
        study.base.near(a, json.loads(json.dumps(p)))
        rp = study.receipt(p, False, {'owned-producer': 'digest'}, ['owned'], 0.)
        ra = study.receipt(a, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
        self.assertEqual(rp['status'], 'COMPLETE')
        self.assertEqual(ra['status'], 'AUDIT_PASS')
        for k in ('outcome', 'support', 'summaries'):
            study.base.near(ra[k], json.loads(json.dumps(rp))[k])
        return p, old

    def test_complete_pipeline_and_double_exclusion(self):
        p, old = self.pipeline(160)
        result = p['results']['paired']
        self.assertEqual(len(result['fold_plan']), 10)
        self.assertEqual(len(result['scored']), 160)
        by_locus = {r['locus']: r for r in old['results']['paired']['scored']}
        for plan in result['fold_plan']:
            for fold in plan['omitted']:
                self.assertFalse(set(plan['fitting_groups']) & set(plan['query_groups'][str(fold)]))
        for outer, records in result['inner_predictions'].items():
            self.assertTrue(all(record['fold'] != int(outer) for record in records))
        for row in result['scored']:
            for record, saved in zip(row['pairs'], by_locus[row['locus']]['pairs'], strict=True):
                for m in study.MODELS:
                    self.assertEqual(record['raw'][m], saved[m+'_log2'][0])

    def test_support_refuses_calibration(self):
        p, _ = self.pipeline(40)
        self.assertEqual(p['outcome'], 'UNASSESSABLE_CALIBRATION_SUPPORT')
        self.assertFalse(p['summaries'])
