from itertools import product
import unittest

import numpy as np

from tools import E1206 as study


class AdjacentRepeatTests(unittest.TestCase):
    def test_exact_kernels_against_all_complete_words(self):
        rng = np.random.default_rng(1206)
        n, cap = 2, 4
        first = rng.dirichlet([2, 3], size=n)
        second = rng.dirichlet([3, 2], size=n)
        inner = rng.dirichlet([4, 3], size=(cap - 2, n, n))
        s1 = first * rng.uniform(.2, .7, first.shape)
        s2 = second * rng.uniform(.2, .7, second.shape)
        s3 = inner * rng.uniform(.2, .7, inner.shape)
        s3[-1] = inner[-1]
        c1, c2, c3 = first - s1, second - s2, inner - s3

        def p_word(start, word):
            if len(word) == 1:
                return s1[start, word[0]]
            if len(word) == 2:
                return c1[start, word[0]] * s2[word]
            p = c1[start, word[0]] * c2[word[:2]]
            for i in range(2, len(word)):
                table = s3 if i == len(word) - 1 else c3
                p *= table[(i - 2, *word[i - 2:i + 1])]
            return p

        exact_t, exact_r = np.zeros((n, n)), np.zeros(n)
        for size in range(1, cap + 1):
            for word in product(range(n), repeat=size):
                for start in range(n):
                    exact_t[start, word[-1]] += p_word(start, word)
                    exact_r[start] += p_word(start, word) * p_word(word[-1], word)
        for audit in (False, True):
            transition, repeats = study.kernels(c1, s1, c2, s2, c3, s3, audit)
            np.testing.assert_allclose(transition, exact_t, atol=1e-13)
            np.testing.assert_allclose(repeats, exact_r, atol=1e-13)

    def test_random_count_opportunity_sum_and_fixed_diagnostic(self):
        transition, repeats = np.array([[1.]]), np.array([.35])
        for mu in (0, .5, 4.7, 10):
            for audit in (False, True):
                self.assertAlmostEqual(study.expected(transition, repeats, mu, audit)[0], .35 * (1 + mu))
        for k in (2, 3, 7):
            self.assertAlmostEqual(study.fixed_count(transition, repeats, k)[0], .35 * (k - 1))

    def test_observed_repeats_exclude_the_supplied_first_word(self):
        events = list(study.base.events([['a'], ['a'], ['a'], ['a', 'i'], ['a', 'i']]))
        for audit in (False, True):
            self.assertEqual(study.observed_repeats(events, audit), (2, 4))
