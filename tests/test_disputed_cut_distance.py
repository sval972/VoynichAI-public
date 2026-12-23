"""Owned geometry and weighted-reference checks for disputed cuts."""

import json
from math import log
import unittest

import numpy as np

from tools import E1273 as study


def frames(n_disputed):
    left, right = [], []
    for j in range(10):
        group, page = f'f{100+j}', f'f{100+j}r'
        for i in range(15):
            ident = dict(source_index=len(left), locus=f'{page}.{i+1}', page=page, group=group, fold=j % 5)
            left.append(dict(ident, line='ao eo or ar ae'))
            right.append(dict(ident, line='ao eo or ar ae'))
    for j in range(n_disputed):
        g = j % 10
        group, page = f'f{100+g}', f'f{100+g}r'
        ident = dict(source_index=len(left), locus=f'{page}.{16+j//10}', page=page, group=group, fold=g % 5)
        left.append(dict(ident, line='a oeo or ar ae'))
        right.append(dict(ident, line='ao eo or ar ae'))
    return dict(zip(study.base.VIEWS, (left, right), strict=True))


class DisputedCutTests(unittest.TestCase):
    def test_span_partition_keeps_both_exclusive_masks(self):
        lengths = ([1, 2, 2, 3, 2, 1], [2, 1, 5, 1, 2])
        expected = [(0, 3, [1], [2]), (3, 8, [5], []), (8, 11, [10], [9])]
        self.assertEqual(list(study.spans(lengths, False)), expected)
        self.assertEqual(list(study.spans(lengths, True)), expected)
        self.assertEqual(study.positions(3), [1, 2])
        self.assertEqual(study.positions(130), [65])
        self.assertEqual(study.positions(131), [])

    def test_conditioning_distinct_pair_has_exact_small_answer(self):
        weights = {1: log(1), 2: log(2), 3: log(3)}
        for audit in (False, True):
            result = study.displacement(weights, 1, audit)
            self.assertAlmostEqual(result['unordered_pair_mass'], 11/36)
            self.assertAlmostEqual(result['expected'], 14/11)
            self.assertAlmostEqual(result['reference_cdf'], 8/11)
            self.assertAlmostEqual(sum(result['probabilities'].values()), 1)

    def test_start_and_interior_factor_equivalence(self):
        rng = np.random.default_rng(17)
        n = len(study.base.UNITS)
        full = rng.uniform(.1, .8, (n+1, n+1, n))
        full /= full.sum(axis=-1, keepdims=True)
        hazard = rng.uniform(.01, .8, full.shape)
        for glyphs in ([2, 4, 1, 0], [3]*66):
            for pos in study.positions(len(glyphs)):
                for prev in (None, 1):
                    p = study.cut_log(glyphs, pos, prev, full, hazard, False)
                    q = study.cut_log(glyphs, pos, prev, full, hazard, True)
                    self.assertAlmostEqual(p, q, places=11)

    def verify(self, n_disputed):
        inputs = frames(n_disputed)
        args = (inputs.__getitem__, lambda: None, (150+n_disputed, n_disputed, min(n_disputed, 10)))
        p, a = [study.run(audit, *args) for audit in (False, True)]
        study.base.near(a, json.loads(json.dumps(p)))
        p_receipt = study.receipt(p, False, {'owned-producer': 'digest'}, ['owned'], 0.)
        a_receipt = study.receipt(a, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
        self.assertEqual(p_receipt['status'], 'COMPLETE')
        self.assertEqual(a_receipt['status'], 'AUDIT_PASS')
        for key in ('outcome', 'support', 'summaries'):
            study.base.near(a_receipt[key], json.loads(json.dumps(p_receipt))[key])
        return p

    def test_both_qualified_phases_and_receipts(self):
        result = self.verify(12)
        self.assertEqual(len(result['results']['paired']['scored']), 12)
        self.assertTrue(result['summaries'])

    def test_unsupported_phases_emit_no_distance_scores(self):
        result = self.verify(3)
        self.assertEqual(result['outcome'], 'UNASSESSABLE_DISPLACEMENT_SUPPORT')
        self.assertEqual(result['summaries'], {})
        self.assertNotIn('scored', result['results']['paired'])
