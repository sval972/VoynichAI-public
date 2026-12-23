import itertools
import unittest

import numpy as np

from tools import E1217 as study


class NativeEdgeExpectationTests(unittest.TestCase):
    def test_two_recursions_match_enumerated_words_with_structural_zero(self):
        grid = np.arange(18, dtype=float).reshape(3, 3, 2)
        full = grid + 1
        full /= full.sum(axis=2, keepdims=True)
        full[2, 2] = 0
        by_age = {4: full[:2, :2, ::-1].copy()}
        hazard = (grid + 1) / 23
        model = full, full, by_age, hazard
        rewards = {3: grid / 17, 4: -grid / 29}
        transitions = study.branches(6, model)
        expected = []
        for initial in (0, 1):
            total = reward_mass = 0
            for word in itertools.product(range(2), repeat=6):
                left, right, probability, reward = initial, 2, 1, 0
                for age, glyph in enumerate(word, 1):
                    i = left, right, glyph
                    emission = by_age[age][i] if age in by_age else full[i]
                    probability *= emission * (hazard[i] if age == 6 else 1 - hazard[i])
                    if age in rewards:
                        reward += rewards[age][i]
                    left, right = right, glyph
                total += probability
                reward_mass += probability * reward
            expected.append((total, reward_mass / total))
        for method in (study.prefix_reward, study.backward_reward):
            mass, score = method(transitions, rewards)
            np.testing.assert_allclose(np.stack((mass, score), axis=1), expected, atol=1e-15, rtol=1e-13)

    def test_clocks_change_only_at_the_native_positions_and_ties_score_zero(self):
        tables = np.full((2, 5, 2, 2, 2), .5)
        for length in range(5, 14):
            expected = [i for i in range(1, length + 1) if 3 <= i <= 7 and
                        3 <= length + 1 - i <= 7 and i != length + 1 - i]
            actual = study.clock_rewards(length, tables)
            self.assertEqual(list(actual), expected)
            self.assertTrue(all(not np.any(arr) for arr in actual.values()))

    def test_word_projection_uses_preceding_last_glyph_and_length(self):
        words = [('k', 'y'), ('a', 'n', 'o', 'l'), ('a', 'o')]
        result = list(study.word_inputs(list(study.base.events(words))))
        self.assertEqual(result, [(study.address.INDEX['y'], 4), (study.address.INDEX['l'], 2)])

    def test_outcomes_require_joint_direction_or_equivalence(self):
        positive = dict(mean=.02, low=.001, high=.04)
        negative = dict(mean=-.02, low=-.04, high=-.001)
        equal = dict(mean=.001, low=-.002, high=.004)
        for first, second, status in [(positive, positive, 'POSITIVE_RESIDUAL'),
                                      (negative, negative, 'NEGATIVE_RESIDUAL'),
                                      (equal, equal, 'EQUIVALENT'),
                                      (negative, positive, 'UNRESOLVED')]:
            self.assertEqual(study.decide({'ZL': {'residual': first}, 'IT': {'residual': second}}), status)
