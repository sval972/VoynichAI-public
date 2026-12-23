"""Owned exact reference and pipeline checks for two changed positions."""

from itertools import combinations, product
import json
import unittest

import numpy as np

from tests.test_count_weighted_reuse import fixture
from tools import E1198, E1285 as study


class DoubleSubstitutionClusteringTests(unittest.TestCase):
    def test_distance_two_filter_and_positions(self):
        words = list(map(tuple, ('aore', 'etre', 'edke', 'odky', 'odk', 'aaa')))
        self.assertEqual(list(study.pairs(words)),
                         [(1, 'ELIGIBLE', [0, 1]), (2, 'ELIGIBLE', [1, 2]), (3, 'ELIGIBLE', [0, 3]),
                          (4, 'DIFFERENT_LENGTH', None), (5, 'NOT_TWO', None)])

    def test_both_partitions_match_scalar_word_evaluator(self):
        rng = np.random.default_rng(1285)
        n = len(study.base.UNITS)
        full = rng.uniform(.05, 1., (n+1, n+1, n))
        full /= full.sum(axis=-1, keepdims=True)
        ages = {age: rng.uniform(.05, 1., (n, n, n)) for age in range(3, 8)}
        for cube in ages.values():
            cube /= cube.sum(axis=-1, keepdims=True)
        model = full, full, ages, rng.uniform(.1, .8, full.shape)
        donor = ('ch', 'a', 'o', 'e', 'y')
        manual = {}
        for i, j in combinations(range(len(donor)), 2):
            logs = []
            for a, b in product(study.base.UNITS, repeat=2):
                if a == donor[i] or b == donor[j]:
                    continue
                word = list(donor)
                word[i], word[j] = a, b
                logs.append(study.prior.prior.direct_word_log(word, donor[-1], model))
            manual[i, j] = float(np.logaddexp2.reduce(logs))
        for estimate in (study.local_masses(donor, model), study.complete_masses(donor, model)):
            self.assertEqual(manual.keys(), estimate.keys())
            np.testing.assert_allclose(list(manual.values()), list(estimate.values()), atol=1e-10, rtol=0)

    def pipeline(self, groups):
        frame, original, aged = fixture(groups)
        for row in frame:
            row['line'] = 'aore etre edke odky'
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

    def test_cluster_positive_and_both_receipts(self):
        result = self.pipeline(15)
        self.assertEqual(result['outcome'], 'CLUSTER_CLUSTERING_ADVANTAGE')
        for r in result['results'].values():
            self.assertEqual(r['support']['categories'], {'contiguous': 240, 'separated': 120})
            for row in r['scored']:
                self.assertAlmostEqual(row['base_contiguous_probability'], .5)

    def test_support_refusal_emits_no_scores(self):
        result = self.pipeline(4)
        self.assertEqual(result['outcome'], 'UNASSESSABLE_CLUSTERING_SUPPORT')
        self.assertFalse(result['summaries'])
