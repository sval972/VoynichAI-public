import unittest

import numpy as np

from tools import E1197 as study


class CompoundRuleTests(unittest.TestCase):
    def test_keeps_compound_mass_context_and_boundary_exactly(self):
        cube = np.arange(1, 76, dtype=float).reshape(5, 5, 3)
        full = study.address.normalize(cube)
        hybrid = study.address.normalize(cube[:, :, ::-1])
        restricted = study.compound_table(hybrid, full, (0, 1))
        np.testing.assert_array_equal(restricted[:, :, 2], full[:, :, 2])
        np.testing.assert_array_equal(restricted[2:, :, :], full[2:, :, :])
        np.testing.assert_array_equal(restricted[:, 2:, :], full[:, 2:, :])
        np.testing.assert_allclose(restricted[:2, :2, :2].sum(axis=2), full[:2, :2, :2].sum(axis=2))
        self.assertNotAlmostEqual(restricted[0, 0, 0], full[0, 0, 0])

    def test_conditional_ratio_agrees_with_proper_table(self):
        raw = np.arange(1, np.prod(study.address.SHAPE) + 1, dtype=float).reshape(study.address.SHAPE)
        full = study.address.normalize(raw)
        hybrid = study.address.normalize(raw[:, :, ::-1])
        restricted = study.compound_table(hybrid, full, study.SINGLE)
        word = ['a', 'i', 'o', 'ch', 'd']
        events = list(study.base.events([['q'], word]))
        row = dict(events=events, triple_single=1)
        study.base.near(list(study.scores(row, hybrid, full, None, False)),
                        list(study.scores(row, hybrid, full, restricted, True)))
        self.assertNotAlmostEqual(study.scores(row, hybrid, full, restricted, True)[2], 0)

    def test_bidirectional_decision(self):
        singleton = dict(full_minus_compound=dict(mean=.02, low=.01, high=.03),
                         compound_minus_hybrid=dict(mean=.02, low=.01, high=.03))
        compound = dict(singleton, full_minus_compound=dict(mean=.001, low=-.001, high=.003))
        self.assertEqual(study.decision(dict(ZL=singleton, IT=singleton)), 'SINGLETON_JOINT_ADVANTAGE')
        self.assertEqual(study.decision(dict(ZL=compound, IT=compound)), 'COMPOUND_RULE_SUFFICIENT')
        self.assertEqual(study.decision(dict(ZL=singleton, IT=compound)), 'UNRESOLVED')
