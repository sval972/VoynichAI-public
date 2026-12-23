import unittest

import numpy as np

from tools import E1223 as study


class DistantFinalGlyphTests(unittest.TestCase):
    def test_word_fields_are_distinct_positions_and_do_not_use_target(self):
        alphabet = study.base.UNITS
        for length in range(1, 15):
            word = list(alphabet[:length])
            projected = study.project_word(word)
            if length not in study.LENGTHS:
                self.assertIsNone(projected)
                continue
            size, left, right, target, first, third = projected
            self.assertEqual((size, left, right, target, first, third),
                             (length, length-3, length-2, length-1, 0, length-4))
            changed = study.project_word(word[:-1]+[alphabet[-1]])
            self.assertEqual(changed[:3]+changed[4:], projected[:3]+projected[4:])

    def test_final_probability_accounts_for_age_and_stopping(self):
        full = np.full((3, 3, 2), .5)
        by_age = {6: np.broadcast_to([.25, .75], (2, 2, 2))}
        hazard = np.broadcast_to([.8, .4], full.shape)
        model = full, full, by_age, hazard
        events = [(6, 0, 0, 0, 0, 0), (9, 0, 0, 0, 0, 0)]
        probabilities = np.exp(study.final_masses(model, events))
        np.testing.assert_allclose(probabilities, [[.4, .6], [2/3, 1/3]], atol=1e-14)

    def test_unseen_levels_back_off_exactly_and_audit_agrees(self):
        model = np.log([[.3, .7], [.6, .4], [.3, .7]])
        labels = np.array([0, 0, 1])
        categories = np.array([0, 0, 2])
        fit = [study.level_weights(model, labels, categories, 4, audit) for audit in (False, True)]
        np.testing.assert_allclose(fit[0], fit[1], atol=1e-12)
        np.testing.assert_array_equal(fit[0][[1, 3]], [[0, 0], [0, 0]])
        for audit in (False, True):
            gain, fallback = study.scores(model[0], (6, 0, 1, 1, 1, 3),
                                          (np.zeros((13, 2)), fit, [{0, 2}, {0, 2}]), audit)
            np.testing.assert_array_equal(gain, [0, 0, 0])
            self.assertEqual(fallback, (True, True))

    def test_winner_requires_both_rivals_and_both_views(self):
        positive = dict(mean=.02, low=.01, high=.03)
        negative = dict(mean=-.02, low=-.03, high=-.01)
        mixed = dict(mean=.01, low=-.01, high=.03)
        for first, third, delta, expected in [(positive, positive, positive, 'FIRST_WINS'),
                                               (positive, positive, negative, 'THIRD_BACK_WINS'),
                                               (positive, positive, mixed, 'BOTH_OVER_BASE'),
                                               (mixed, mixed, positive, 'NEITHER_OVER_BASE')]:
            view = dict(zip(study.MEASURES, (first, third, delta), strict=True))
            self.assertEqual(study.decide({'ZL': view, 'IT': view}), expected)
