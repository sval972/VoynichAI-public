"""Owned controls for exact conditional substitution scoring."""

import json
import unittest

import numpy as np

from tests.test_count_weighted_reuse import fixture
from tools import E1198, E1284 as study


class SubstitutionPositionTests(unittest.TestCase):
    def test_pairs_classify_one_substitution_only(self):
        words = list(map(tuple, ('aor', 'eor', 'eer', 'eet', 'ee', 'et', 'aro', 'eto')))
        results = list(study.pairs(words))
        self.assertEqual(results[:3], [(1, 'ELIGIBLE', 0), (2, 'ELIGIBLE', 1), (3, 'ELIGIBLE', 2)])
        self.assertEqual(results[3:], [(4, 'DIFFERENT_LENGTH', None), (5, 'TOO_SHORT', None),
                                       (6, 'DIFFERENT_LENGTH', None), (7, 'ZERO_OR_MULTIPLE', None)])

    def test_local_factor_update_matches_direct_complete_probabilities(self):
        rng = np.random.default_rng(1284)
        n = len(study.base.UNITS)
        full = rng.uniform(.05, 1., (n+1, n+1, n))
        full /= full.sum(axis=-1, keepdims=True)
        ages = {age: rng.uniform(.05, 1., (n, n, n)) for age in range(3, 8)}
        for cube in ages.values():
            cube /= cube.sum(axis=-1, keepdims=True)
        model = full, full, ages, rng.uniform(.1, .8, full.shape)
        for donor in (tuple('aoe'), ('ch', 'o', 'e', 'y', 'n')):
            p, a = [list(study.candidate_logs(donor, model, audit)) for audit in (False, True)]
            self.assertEqual(len(p), len(donor)*(n-1))
            self.assertEqual(len({word for _, word, _ in p}), len(p))
            self.assertEqual([r[:2] for r in p], [r[:2] for r in a])
            np.testing.assert_allclose([r[2] for r in p], [r[2] for r in a], atol=1e-10, rtol=0)
            all_predictions = [study.predict(donor, p[0][1], model, audit) for audit in (False, True)]
            study.base.near(*all_predictions)
            self.assertAlmostEqual(sum(all_predictions[0]['base_position_probability']), 1)

    def pipeline(self, groups):
        frame, original, aged = fixture(groups)
        for row in frame:
            row['line'] = 'aor eor tor dor kor ker'
        lines, _ = study.base.project(frame, False)
        fit = E1198.fit(lines, False)
        aged['rows'] = [E1198.score(row, fit, False) for row in lines]
        p, a = [study.run(audit, lambda _: (frame, original, aged), lambda: None) for audit in (False, True)]
        study.base.near(a, json.loads(json.dumps(p)))
        rp = study.receipt(p, False, {'owned-producer': 'digest'}, ['owned'], 0.)
        ra = study.receipt(a, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
        self.assertEqual(rp['status'], 'COMPLETE')
        self.assertEqual(ra['status'], 'AUDIT_PASS')
        for k in ('outcome', 'support', 'summaries'):
            study.base.near(ra[k], json.loads(json.dumps(rp))[k])
        return p

    def test_edge_positive_and_complete_receipts(self):
        result = self.pipeline(12)
        self.assertEqual(result['outcome'], 'EDGE_SUBSTITUTION_ADVANTAGE')
        for r in result['results'].values():
            self.assertEqual(r['support']['categories'], {'edge': 384, 'inner': 96})

    def test_support_refuses_scores(self):
        result = self.pipeline(4)
        self.assertEqual(result['outcome'], 'UNASSESSABLE_SUBSTITUTION_SUPPORT')
        self.assertFalse(result['summaries'])
