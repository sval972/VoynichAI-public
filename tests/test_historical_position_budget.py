import unittest

import numpy as np

from tools import E1201 as study


class HistoricalBudgetTests(unittest.TestCase):
    def test_exact_sample_and_independent_assignment(self):
        counts = np.array([[[0, 2], [0, 7]], [[5, 0], [2, 1]]])
        for size in (0, 7, int(counts.sum())):
            draw, digest = study.sample(counts, size, 121, False)
            other, audit_digest = study.sample(counts, size, 121, True)
            np.testing.assert_equal(draw, other)
            self.assertEqual(digest, audit_digest)
            self.assertEqual(draw.sum(), size)
            self.assertTrue(np.all(draw <= counts))

    def test_budget_recovery_checks_each_cell(self):
        count = np.ones((5, 2, 2, 2), dtype=int)
        other = np.zeros((3, 3, 2), dtype=int)
        other[:-1, :-1] = 6
        age = {'fits': {str(i): dict(groups=['a'], counts=count.tolist()) for i in range(5)}}
        pooled = {'folds': {str(i): dict(groups=['a'], visits=other.tolist()) for i in range(5)}}
        self.assertEqual(study.budgets(age, pooled), [[8] * 6] * 5)
        pooled['folds']['0']['visits'][0][0][0] = 4
        with self.assertRaises(AssertionError):
            study.budgets(age, pooled)

    def test_decision_keeps_all_three_fits_and_both_readings(self):
        loss = dict(fit_means=[-.02, -.02, -.02], bootstrap=dict(summary=dict(low=-.03, high=-.01)))
        win = dict(fit_means=[.02, .02, .02], bootstrap=dict(summary=dict(low=.01, high=.03)))
        self.assertEqual(study.decision(dict(facs=loss, dipl=loss)), 'DEFICIT_PERSISTS')
        self.assertEqual(study.decision(dict(facs=win, dipl=win)), 'REVERSAL')
        self.assertEqual(study.decision(dict(facs=win, dipl=loss)), 'MIXED')
        self.assertEqual(study.decision(dict(facs=loss, dipl=dict(loss, fit_means=[-.02, -.02, -.001]))), 'MIXED')
