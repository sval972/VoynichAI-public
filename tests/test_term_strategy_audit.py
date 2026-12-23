import unittest
from itertools import product

from tools.term_strategy_audit import hidden_under_rotation


class PhaseTests(unittest.TestCase):
    def test_against_direct_rotations_and_erasure(self):
        words = list(product(range(2), repeat=4))
        for a, b, hole in product(words, words, range(4)):
            actual = set()
            for shift in range(4):
                x, y = (word[shift:] + word[:shift] for word in (a, b))
                actual.add(x[:hole] + x[hole + 1:] == y[:hole] + y[hole + 1:])
            self.assertEqual(hidden_under_rotation(a, b, hole), True in actual)
