import unittest

import numpy as np

from tools import E1199 as study


class PositionTransportTests(unittest.TestCase):
    def test_recovers_exact_ages_and_rejects_bad_multiplicity(self):
        size = len(study.base.UNITS)
        folds = np.zeros((5, 5, size, size, size), dtype=int)
        for i in range(5):
            folds[i, i, 0, 0, 0] = i + 1
        cubes = folds.sum(axis=0)[None] - folds
        np.testing.assert_equal(study.recover(cubes, [1, 2, 3, 4, 5]), folds.sum(axis=0))
        cubes[0, 0, 0, 0, 0] += 1
        with self.assertRaises(AssertionError):
            study.recover(cubes, [1, 2, 3, 4, 5])

    def test_no_future_length_or_hidden_first_word_needed(self):
        word = ['a', 'i', 'o', 'd', 'y', 'r', 'e', 'k']
        expected = [tuple(word[i - 2:i + 1]) for i in range(2, 7)]
        for audit in (False, True):
            events = study.positioned([word, ['q']], audit)
            self.assertEqual([cell for _, cell in events], expected)
            self.assertEqual([age for age, _ in events], list(range(5)))
            for first in (['p'], ['a', 'i', 'r']):
                replay = study.base.events([first, word, ['q']], audit)
                self.assertEqual([cell for cell, age, _ in replay if age in study.position.AGES], expected)

    def test_independent_bundle_and_score(self):
        size = len(study.base.UNITS)
        prior = np.full((size,) * 3, 1 / size).tolist()
        counts = np.zeros((5, size, size, size), dtype=int)
        counts[0, 0, 0, 0] = 6
        bundle = [study.frozen_models(counts, dict(hybrid=prior, full=prior), audit) for audit in (False, True)]
        np.testing.assert_allclose(*bundle, atol=1e-10)
        rows = [({'group': 'f1'}, [['q', 'q', 'q'], ['a', 'i']])]
        a, b = [study.evaluate(rows, model, 0, audit) for model, audit in zip(bundle, (False, True))]
        study.base.near(a, b)
        self.assertEqual(a['records'][0]['glyphs'], 5)
        self.assertEqual(a['records'][0]['targets'], 1)
