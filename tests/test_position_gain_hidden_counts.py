from fractions import Fraction
from itertools import product
import math
import unittest

import numpy as np

from tools import E1205 as study


class HiddenCountTests(unittest.TestCase):
    def test_all_count_coefficients_match_fixed_count_recurrence(self):
        rng = np.random.default_rng(1205)
        n, cap = 8, 3
        cont = rng.uniform(.01, .4, (n, 3, cap))
        stop = rng.uniform(.01, .4, (n, 3, cap))
        cont[:, :, -1] = 0
        forward = study.spectrum_forward(cont, stop)
        np.testing.assert_allclose(forward, study.spectrum_backward(cont, stop), atol=1e-12)
        self.assertTrue(np.isneginf(forward[:, :3]).all())
        for k in range(3, n + 1):
            np.testing.assert_allclose(forward[:, k], np.array(study.spaces.forward(cont, stop, k)) * study.LOG2)

    def test_one_symbol_count_distributions_normalize(self):
        for k in range(2, 5):
            summed = 0.
            for n in range(k, 3*k + 1):
                cont = np.broadcast_to([.7, .5, 0.], (n, 1, 3))
                stop = 1 - cont
                summed += math.exp(study.spectrum_forward(cont, stop)[0, k])
            self.assertAlmostEqual(summed, 1.)

    def test_shared_gamma_sum_matches_explicit_count_choices(self):
        spectra = [np.array([[-np.inf, -np.inf, math.log(.3), math.log(.2)]]),
                   np.array([[-np.inf, -np.inf, math.log(.4), math.log(.6), math.log(.1)]])]
        mu = Fraction(5, 3)
        expected = math.fsum(2**study.true_count_prior((i, j), mu) * math.exp(spectra[0][0, i] + spectra[1][0, j])
                            for i, j in product(range(2, 4), range(2, 5)))
        for audit in (False, True):
            result = study.gamma_group(spectra, mu, audit, lambda: None)
            self.assertAlmostEqual(2**result[0], expected)

    def test_tiny_probabilities_remain_finite(self):
        n = 180
        cont = np.full((n, 1, 65), 1e-15)
        cont[:, :, -1] = 0.
        stop = np.full_like(cont, 1e-16)
        forward = study.spectrum_forward(cont, stop)
        backward = study.spectrum_backward(cont, stop)
        np.testing.assert_allclose(forward, backward)
        self.assertTrue(np.isfinite(forward[0, 6]))
