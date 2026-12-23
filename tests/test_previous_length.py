import unittest

from tools import E1182 as base, E1188 as carry


class PreviousLengthTests(unittest.TestCase):
    def test_indexing_and_exclusion(self):
        words = [['o'] * n for n in (8, 4, 5, 2, 6, 1)]
        line = dict(events=list(base.events(words)), supplied_tail_words=len(words) - 1)
        events = list(carry.targets(line, False))
        self.assertEqual(events, list(carry.targets(line, True)))
        self.assertEqual([row[1:] for row in events],
                         [(1, False, True, False), (2, True, True, False)]
                         + [(age, age == 6, False, True) for age in range(1, 7)])

    def test_no_interior_word_with_both_lags(self):
        words = [['o'], ['a'], ['q'], ['e']]
        for audit in (False, True):
            line = dict(events=list(base.events(words)), supplied_tail_words=3)
            self.assertEqual(list(carry.targets(line, audit)), [])

    def test_signal_on_the_near_lag_only(self):
        cells = [[(.5, 10, 20)], [(.5, 2, 10)], [(.5, 8, 10)], [(.5, 5, 10)], [(.5, 5, 10)]]
        shifts = carry.fit_offsets(cells, False)
        base.near(shifts, carry.fit_offsets(cells, True))
        self.assertAlmostEqual(shifts[0], 0)
        self.assertLess(shifts[1][0], 0)
        self.assertGreater(shifts[1][1], 0)
        self.assertAlmostEqual(shifts[2][0], 0)
        self.assertAlmostEqual(shifts[2][1], 0)
