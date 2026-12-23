from itertools import combinations
import unittest

from tools import E1191 as stock


class SupportStockTests(unittest.TestCase):
    def test_exhaustive_small_age_sets_against_search(self):
        universe = [(age, stop) for age in range(1, 5) for stop in (False, True)]
        for mask in range(1, 1 << len(universe)):
            events = [event for index, event in enumerate(universe) if mask & (1 << index)]
            counts = [n for n in (1, 2) if any(
                all(any((age >= threshold) == stop for threshold in choice) for age, stop in events)
                for choice in combinations(range(1, 6), n))]
            actual = stock.thresholds(events, False)
            self.assertEqual(len(actual), min(counts))
            self.assertEqual(actual, stock.thresholds(events, True))

    def test_equal_age_conflict_and_unshared_cells(self):
        cells = [('a', 'b', 'c'), ('b', 'a', 'c'), ('a', 'b', 'd')]
        line = dict(events=[(cells[0], 2, False), (cells[0], 2, True), (cells[1], 2, False),
                            (cells[1], 3, True), (cells[2], 1, True)], group='f1')
        first = stock.inventory([line], False, lambda: None)
        self.assertEqual(first, stock.inventory([line], True, lambda: None))
        self.assertEqual(first['summary']['fixed'], 5)
        self.assertEqual(first['summary']['threshold'], 4)
        self.assertEqual(first['summary']['saving'], 1)

    def test_one_mark_upper_age_boundary(self):
        self.assertEqual(stock.thresholds([(64, False)], False), [65])
        self.assertEqual(stock.thresholds([(64, True)], True), [64])
        self.assertEqual(stock.thresholds([(63, False), (64, True)], False), [64])
