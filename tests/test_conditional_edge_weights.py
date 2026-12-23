import unittest

import numpy as np

from tools import E1222 as study


class ConditionalEdgeWeightsTests(unittest.TestCase):
    def test_derivatives_match_finite_differences(self):
        mass = np.log([[.7, .2, .1], [.2, .3, .5], [.4, .4, .2]])
        target, weights = np.array([2, 1, 3]), np.array([1, 2, 3])
        offset = np.array([.1, -.3, .2])
        _, gradient, hessian = study.objective(offset, mass, target, weights, True)
        eps = 1e-5
        for i, vector in enumerate(np.eye(3)):
            plus = study.objective(offset+eps*vector, mass, target, weights, False)
            minus = study.objective(offset-eps*vector, mass, target, weights, False)
            self.assertAlmostEqual(gradient[i], (plus[0]-minus[0])/(2*eps), places=8)
            np.testing.assert_allclose(hessian[:, i], (plus[1]-minus[1])/(2*eps), atol=1e-9, rtol=0)
        self.assertGreaterEqual(np.linalg.eigvalsh(hessian).min(), study.RIDGE-1e-12)

    def test_identical_context_matches_closed_stationary_equation(self):
        mass = np.tile(np.log([.5, .5]), (10, 1))
        observed = np.array([0]*7 + [1]*3)
        a, b = [study.fit_offset(mass, observed, audit) for audit in (False, True)]
        np.testing.assert_allclose(a, b, atol=1e-12, rtol=0)
        self.assertAlmostEqual(a.sum(), 0, places=12)
        self.assertAlmostEqual(10/(1+np.exp(-2*a[0]))-7+study.RIDGE*a[0], 0, places=8)
        self.assertGreater(a[0], 0)

    def test_context_already_explains_balanced_outcomes(self):
        mass = np.log(np.array([[.75, .25]]*4 + [[.25, .75]]*4))
        labels = np.array([0, 0, 0, 1, 0, 1, 1, 1])
        for audit in (False, True):
            np.testing.assert_allclose(study.fit_offset(mass, labels, audit), [0, 0], atol=1e-12, rtol=0)

    def test_score_uses_correct_stratum_and_normalizes_all_models(self):
        mass = np.log([.6, .4])
        shared = np.array([.1, -.1])
        clocks = np.zeros((2, 5, 2))
        clocks[0, 1] = [-.1, .1]
        clocks[1, 3] = [.3, -.3]
        models = np.stack((mass, mass+shared, mass+shared+clocks[0, 1], mass+shared+clocks[1, 3]))
        p = np.exp(models)
        p /= p.sum(axis=1, keepdims=True)
        for glyph in range(2):
            expected = np.log2(p[[2, 3, 3, 1], glyph]/p[[1, 1, 2, 0], glyph])
            for audit in (False, True):
                np.testing.assert_allclose(study.score(mass, glyph, 1, 3, (shared, clocks), audit), expected,
                                           atol=1e-13, rtol=0)
