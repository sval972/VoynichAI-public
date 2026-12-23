import itertools
import math
import unittest

import numpy as np

from tools import E1214 as study


class LengthChargedClockTests(unittest.TestCase):
    def setUp(self):
        grid = np.arange(18, dtype=float).reshape(3, 3, 2)
        full = grid + 1
        full /= full.sum(axis=2, keepdims=True)
        hazard = (grid + 1) / 25
        by_age = {4: full[:2, :2, ::-1].copy()}
        self.model = full, full, by_age, hazard

    def independent_probability(self, word, initial):
        _, full, by_age, hazard = self.model
        left, right = initial, 2
        probability = 1
        for i, glyph in enumerate(word, 1):
            emission = by_age.get(i, full)[left, right, glyph]
            stop = hazard[left, right, glyph]
            probability *= emission * (stop if i == len(word) else 1 - stop)
            left, right = right, glyph
        return probability

    def test_enumerated_length_and_conditional_spelling_probabilities(self):
        for length in (1, 2, 4, 6):
            for audit in (False, True):
                masses, conditional = study.length_factors(length, self.model, audit)
                for initial in (0, 1):
                    original, replacements = [], []
                    for word in itertools.product(range(2), repeat=length):
                        left, right = initial, 2
                        factors, altered = [], []
                        for i, glyph in enumerate(word, 1):
                            p = conditional[i - 1][left, right, glyph]
                            factors.append(p)
                            altered.append((.35, .65)[glyph] if length == 6 and i in (3, 4) else p)
                            left, right = right, glyph
                        expected = self.independent_probability(word, initial)
                        original.append(expected)
                        self.assertAlmostEqual(masses[initial, 2] * math.prod(factors), expected, places=14)
                        replacements.append(masses[initial, 2] * math.prod(altered))
                    self.assertAlmostEqual(masses[initial, 2], sum(original), places=14)
                    self.assertAlmostEqual(sum(replacements), sum(original), places=14)

    def test_all_lengths_normalize_at_forced_stop_cap(self):
        masses = [study.length_factors(length, self.model, False)[0][:2, 2]
                  for length in range(1, study.base.AGE_CAP + 1)]
        np.testing.assert_allclose(np.sum(masses, axis=0), [1, 1], rtol=0, atol=1e-14)

    def test_next_glyph_rows_normalize_without_future_identities(self):
        _, probabilities = study.length_factors(6, self.model, True)
        for by_address in probabilities:
            np.testing.assert_allclose(by_address.sum(axis=2), np.ones((3, 3)), rtol=0, atol=1e-14)

    def test_replacement_difference_cancels_common_length_conditioning(self):
        index = study.address.INDEX
        n = len(study.base.UNITS)
        full = np.full((n + 1, n + 1, n), 1 / n)
        model = full, full, {}, np.full(full.shape, .25)
        events = [(cell, age, stop) for cell, age, stop in
                  study.base.events([('k',), ('a', 'e', 'o', 'a', 'n', 'y')])]
        factors = study.length_factors(6, model, False)
        tables = np.full((2, 5, n, n, n), 1 / n)
        tables[1, 1, index['a'], index['e'], index['o']] *= 2
        tables[1, 1, index['a'], index['e'], index['y']] = 0
        terms = [math.log2((.25 if stop else .75) / n) for _, _, stop in events]
        for audit in (False, True):
            start, end, changed = study.score_word(events, terms, factors, tables, audit)
            self.assertEqual(changed, 2)
            self.assertAlmostEqual(end - start, 1)
