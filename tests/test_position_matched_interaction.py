import unittest

import numpy as np

from tools import E1198 as study


class PositionInteractionTests(unittest.TestCase):
    def test_age_cubes_do_not_include_boundary_or_late_positions(self):
        line = dict(events=list(study.base.events([['q'], ['a'] * 9, ['i', 'o', 'd']])))
        production = study.age_cubes([line], False)
        np.testing.assert_equal(production, study.age_cubes([line], True))
        np.testing.assert_equal(production.sum(axis=(1, 2, 3)), [2, 1, 1, 1, 1])

    def test_position_models_remove_only_interaction(self):
        counts = np.array([[[9., 1.], [1., 9.]], [[1., 9.], [9., 1.]]])
        prior = np.full((2, 2, 2), .5)
        for audit in (False, True):
            separable, full = study.fit_position(counts, prior, audit)
            np.testing.assert_allclose(separable, .5)
            self.assertAlmostEqual(full[0, 0, 0], 11 / 14)
            np.testing.assert_allclose(full.sum(axis=2), 1)

    def test_other_positions_are_identical(self):
        table = np.full((2, 2, 2), .5)
        model = (table, table, table, {age: (table, table) for age in study.AGES}, None)
        for age in (1, 2, 8, 20):
            self.assertEqual(study.glyph_probabilities((0, 1, 0), age, model), (.5,) * 4)

    def test_decision_keeps_both_witnesses(self):
        pos = dict(age_full_minus_age_sep=dict(mean=.001, low=-.002, high=.004),
                   age_sep_minus_pooled_sep=dict(mean=.01, low=.007, high=.012),
                   pooled_full_minus_age_sep=dict(mean=.001, low=-.001, high=.003))
        joint = dict(pos, age_full_minus_age_sep=dict(mean=.01, low=.008, high=.013))
        self.assertEqual(study.decision(dict(ZL=pos, IT=pos)), 'POSITION_SUFFICIENT')
        self.assertEqual(study.decision(dict(ZL=joint, IT=joint)), 'POSITION_MATCHED_JOINT_ADVANTAGE')
        self.assertEqual(study.decision(dict(ZL=pos, IT=joint)), 'UNRESOLVED')
