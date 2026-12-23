from itertools import product
import unittest

import numpy as np

from tools import E1208 as study


class MatchedLagTests(unittest.TestCase):
    def test_both_lags_match_explicit_three_word_enumeration(self):
        rng = np.random.default_rng(1208)
        first = rng.dirichlet([2, 3], size=2)
        second = rng.dirichlet([3, 2], size=2)
        inner = rng.dirichlet([2, 2], size=(1, 2, 2))
        s1, s2, s3 = first * .4, second * .6, inner
        c1, c2, c3 = first - s1, second - s2, inner - s3
        words = [word for length in (1, 2, 3) for word in product(range(2), repeat=length)]

        def p_word(initial, word):
            if len(word) == 1:
                return s1[initial, word[0]]
            if len(word) == 2:
                return c1[initial, word[0]] * s2[word]
            return c1[initial, word[0]] * c2[word[:2]] * s3[(0, *word)]

        exact = np.zeros((2, 2))
        for state in range(2):
            for a, b, c in product(words, repeat=3):
                p = p_word(state, a) * p_word(a[-1], b) * p_word(b[-1], c)
                exact[state] += p * np.array([b == c, a == c])
        for audit in (False, True):
            law = study.kernels(c1, s1, c2, s2, c3, s3, audit)
            np.testing.assert_allclose(study.expectation(*law, 3, audit), exact, atol=1e-13)
            np.testing.assert_equal(study.expectation(*law, 2, audit), np.zeros((2, 2)))

    def test_same_number_of_opportunities_for_both_lags(self):
        transition, near, far = np.array([[1.]]), np.array([.15]), np.array([.20])
        for audit in (False, True):
            np.testing.assert_allclose(study.expectation(transition, near, far, 10, audit), [[1.2, 1.6]])

    def test_distance_conclusion_separate_from_common_deficit(self):
        positive = dict(mean=.03, low=.02, high=.04)
        zero = dict(mean=0., low=-.01, high=.01)
        view = dict(near=positive, far=positive, near_minus_far=zero)
        self.assertEqual(study.decisions(dict(ZL=view, IT=view)), ('BOTH_LAGS_UNDERPREDICT', 'UNRESOLVED_DISTANCE'))
