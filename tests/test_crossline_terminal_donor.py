import unittest

import numpy as np

from tools import E1212 as study


class CrossLineTerminalTests(unittest.TestCase):
    def test_geometry_does_not_bridge_gaps_or_excluded_members(self):
        def row(n, previous):
            return dict(locus=f'f1r.{n}', page='f1r', group='f1', fold=0, source_index=n,
                        analysis_role='train', predecessor_locus=f'f1r.{previous}' if previous else None)

        geometry = [row(i, i - 1) for i in range(1, 7)] + [row(7, None), row(8, 7)]
        admitted = [item for item in geometry if item['source_index'] != 4]
        split = {'f1': dict(split='train', pages=['f1r'])}
        plans = [study.readiness(geometry, admitted, split, {'f1': 0}, audit) for audit in (False, True)]
        self.assertEqual(plans[0], plans[1])
        self.assertEqual(plans[0]['triples'], [['f1r.1', 'f1r.2', 'f1r.3']])
        self.assertEqual(plans[0]['geometry_only'], ['f1r.4'])
        self.assertFalse(plans[0]['ready'])

    def test_shifted_source_identity_is_rejected(self):
        row = dict(locus='f1r.1', page='f1r', group='f1', fold=0, source_index=1,
                   analysis_role='train', predecessor_locus=None)
        shifted = {**row, 'source_index': 2}
        with self.assertRaises(AssertionError):
            study.readiness([row], [shifted], {'f1': dict(split='train', pages=['f1r'])}, {'f1': 0}, False)

    def test_same_target_and_equal_donors(self):
        probability = {'a': .2, 'b': .1}.__getitem__
        self.assertAlmostEqual(study.score('a', 'a', 'b', probability)['residual'], .9)
        self.assertAlmostEqual(study.score('a', 'b', 'a', probability)['residual'], -.9)
        equal = study.score('a', 'a', 'a', probability)
        self.assertEqual(equal['observed'], {'near': 1, 'far': 1})
        self.assertEqual(equal['residual'], 0)

    def test_direct_word_probability_matches_shared_kernel(self):
        n = len(study.base.UNITS)
        tables = np.full((n + 1, n + 1, n), 1 / n)
        hazard = np.full(tables.shape, .3)
        ages = {age: tables[:n, :n].copy() for age in range(3, 8)}
        ages[4][:, :, study.address.INDEX['e']] *= 2
        model = tables, tables, ages, hazard
        for word in [('a',), ('a', 'e'), ('a', 'e', 'i', 'e', 'o', 'n', 'y', 'r')]:
            ref = study.reference_probability(word, 'k', model)
            actual = 2**study.latent.anchor_log(word, study.address.INDEX['k'], model)
            self.assertAlmostEqual(ref / actual, 1, places=13)

    def test_decision_requires_both_witnesses(self):
        near = dict(mean=.02, low=.001, high=.04)
        far = dict(mean=-.02, low=-.04, high=-.001)
        equal = dict(mean=.001, low=-.001, high=.003)
        for row, expected in [(near, 'NEAR_ADVANTAGE'), (far, 'FAR_ADVANTAGE'), (equal, 'EQUIVALENT')]:
            self.assertEqual(study.decide({'ZL': row, 'IT': row}), expected)
        self.assertEqual(study.decide({'ZL': near, 'IT': far}), 'UNRESOLVED')
