from fractions import Fraction
from itertools import product
import unittest

from tools import E1189 as count


class AdjacentCountTests(unittest.TestCase):
    def test_exhaustive_capped_normalization_and_audit(self):
        cap = 3
        sums = [[Fraction(0) for _ in range(3)] for _ in range(4 * cap + 1)]
        for xs in product(range(cap + 1), repeat=4):
            direct = count.probabilities(xs, cap)
            self.assertEqual(direct, count.probabilities(xs, cap, audit=True))
            for index, probability in enumerate(direct):
                sums[sum(xs)][index] += probability
        self.assertEqual(sums, [[1, 1, 1]] * (4 * cap + 1))

    def test_permutation_and_same_marginals(self):
        xs = (3, 2, 0, 0)
        shared, adjacent, crossed = count.probabilities(xs)
        self.assertGreater(adjacent, crossed)
        self.assertEqual(count.probabilities((3, 0, 2, 0)), [shared, crossed, adjacent])
        for first in range(4):
            matching = [count.probabilities((first, *tail), 3)
                        for tail in product(range(4), repeat=3) if first + sum(tail) == 6]
            self.assertEqual(sum(p[1] for p in matching), sum(p[2] for p in matching))

    def test_zero_and_full_capacity(self):
        for xs in ((0, 0, 0, 0), (61, 61, 61, 61)):
            self.assertEqual(count.probabilities(xs), [1, 1, 1])
            self.assertEqual(count.probabilities(xs, audit=True), [1, 1, 1])

    def test_geometry_disjoint_and_never_bridges(self):
        rows = {str(i): {'source_index': i} for i in range(14)}
        following = {str(i): str(i + 1) for i in (*range(8), 10, 11, 12)}
        previous = {b: a for a, b in following.items()}
        expected = [('0', '1', '2', '3'), ('4', '5', '6', '7'), ('10', '11', '12', '13')]
        self.assertEqual(count.partition(rows, previous, following, False), expected)
        self.assertEqual(count.partition(rows, previous, following, True), expected)
