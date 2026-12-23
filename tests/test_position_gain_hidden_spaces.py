from itertools import combinations
import math
import unittest

import numpy as np

from tools import E1204 as study


class HiddenPositionTests(unittest.TestCase):
    def test_against_every_placement_with_position_dependent_weights(self):
        rng = np.random.default_rng(1204)
        n, k, cap = 8, 3, 5
        cont = rng.random((n, 3, cap)) * .3
        stop = rng.random((n, 3, cap)) * .3
        cont[:, :, -1] = 0
        mass = np.zeros(3)
        for boundaries in combinations(range(n - 1), k - 1):
            a = 0
            weight = np.ones(3)
            for i in range(n):
                if a == cap:
                    weight *= 0
                    break
                if i == n - 1 or i in boundaries:
                    weight *= stop[i, :, a]
                    a = 0
                else:
                    weight *= cont[i, :, a]
                    a += 1
            mass += weight
        np.testing.assert_allclose(study.forward(cont, stop, k), np.log2(mass), atol=1e-12)
        np.testing.assert_allclose(study.backward(cont, stop, k), np.log2(mass), atol=1e-12)

    def test_one_glyph_alphabet_normalizes_over_all_lengths(self):
        cap, k = 3, 4
        total = 0.
        for n in range(k, cap * k + 1):
            cont = np.broadcast_to([.6, .3, 0.], (n, 1, cap))
            stop = 1 - cont
            result = study.forward(cont, stop, k)[0]
            self.assertAlmostEqual(result, study.backward(cont, stop, k)[0])
            total += 2**result
        self.assertAlmostEqual(total, 1)

    def test_boundary_and_position_addresses_are_correct(self):
        size = len(study.address.STATES)
        full = np.full((size, size, size - 1), 1 / (size - 1))
        hybrid = full.copy()
        hybrid[0, 1, 2] = .1
        ages = {a: full[:-1, :-1].copy() for a in study.position.AGES}
        ages[3][0, 1, 2] = .2
        h = np.full(full.shape, .5)
        h[3, -1, 0] = .2
        h[-1, 0, 1] = .4
        cont, stop = study.weights([0, 1, 2], 3, hybrid, full, ages, h)
        self.assertAlmostEqual(stop[0, 0, 0], .2 / (size - 1))
        self.assertAlmostEqual(stop[1, 1, 1], .4 / (size - 1))
        np.testing.assert_allclose((cont + stop)[2, :, 2], [.1, 1 / (size - 1), .2])
        self.assertTrue(np.all(cont[:, :, -1] == 0))

    def test_scaled_scores_stay_finite_on_tiny_probabilities(self):
        cont = np.full((200, 1, 65), 1e-15)
        stop = cont.copy()
        self.assertTrue(math.isfinite(study.forward(cont, stop, 10)[0]))
        self.assertAlmostEqual(study.forward(cont, stop, 10)[0], study.backward(cont, stop, 10)[0])
