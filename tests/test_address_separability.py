import unittest

import numpy as np

from tools import E1192 as address


class AddressSeparabilityTests(unittest.TestCase):
    def test_exact_separable_fixture_and_absent_address(self):
        lr = np.array([[5, 9], [4, 0.]])
        lc = np.array([[2, 3], [6, 2.]])
        rc = np.array([[1, 7], [5, 3.]])
        count = lr[:, :, None] * lc[:, None, :] * rc[None, :, :]
        for audit in (False, True):
            prediction = address.probability_tables(count, audit)
            np.testing.assert_allclose(prediction[1], prediction[2], atol=1e-11)
            np.testing.assert_equal(prediction[1, -1, -1], [0., 0.])

    def test_three_way_parity_is_removed_with_same_margins(self):
        counts = np.array([[[9., 1.], [1., 9.]], [[1., 9.], [9., 1.]]])
        p = address.probability_tables(counts, False)
        np.testing.assert_allclose(p[1], .5)
        self.assertAlmostEqual(p[2, 0, 0, 0], .9)
        np.testing.assert_allclose(p, address.probability_tables(counts, True), atol=1e-11)

    def test_margins_are_preserved_on_general_positive_counts(self):
        counts = np.arange(1, 61, dtype=float).reshape(4, 3, 5) ** 1.2
        counts[-1, -1, :] = 0
        model = address.separable(counts)
        for axis in range(3):
            np.testing.assert_allclose(model.sum(axis=axis), counts.sum(axis=axis), rtol=1e-12)
        np.testing.assert_allclose(model, address.separable(counts, True), rtol=2e-11)

    def test_decisions_require_both_witnesses(self):
        adequate = dict(separable_minus_right=dict(mean=.01, low=.007, high=.013),
                        separable_minus_full=dict(mean=-.001, low=-.004, high=.002))
        inadequate = dict(adequate, separable_minus_full=dict(mean=-.01, low=-.013, high=-.007))
        self.assertEqual(address.decision(dict(ZL=adequate, IT=adequate)), 'SEPARABLE_SUFFICIENT')
        self.assertEqual(address.decision(dict(ZL=inadequate, IT=inadequate)), 'JOINT_ADVANTAGE')
        self.assertEqual(address.decision(dict(ZL=adequate, IT=inadequate)), 'UNRESOLVED')
