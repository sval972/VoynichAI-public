import unittest
from collections import Counter

import numpy as np

from tools import E1314 as study


class LocalHistoryTests(unittest.TestCase):
    def test_no_future_adjacent_or_unmatched_band_and_no_duplicate(self):
        row = dict(locus='f0r.10', page='f0r', skeleton=(0, 1))
        def event(line, source, same):
            return line, dict(source_index=source, word_index=2, target_sign=3,
                              skeleton=row['skeleton'] if same else (0, 2))

        records = [event(11, 110, True), event(9, 90, True),
                   event(8, 80, True), event(8, 80, True), event(7, 70, False),
                   event(5, 50, True), event(1, 10, False)]
        same, different = study.matched_history(records, row)
        self.assertEqual(same, [(2, 80, 2, 3)])
        self.assertEqual(different, [(3, 70, 2, 3)])

    def test_exact_count_inventory_does_not_see_adjacent_or_target_line(self):
        slots = {i: ({}, [tuple('aaa')]*i+[tuple('oo')]) for i in range(1, 5)}
        counts = study.exact_counts(slots, 4, 3)
        self.assertEqual(sum(counts.values()), 3)
        self.assertEqual(len(counts), 1)

    def test_weighting_redistributes_only_within_repeat_count_sets(self):
        row = dict(source_sign=0, exact_counts=[0, 1, 1, 0, 0], exact_total=4, matches=1,
                   same=[[2, 0, 0, 1]], different=[[2, 1, 0, 3]])
        p = np.array([0., .15, .35, .15, .35])
        a, b = [study.predict(p, row, audit) for audit in (False, True)]
        for name in a:
            np.testing.assert_allclose(a[name], b[name])
            self.assertAlmostEqual(a[name].sum(), 1.)
            self.assertAlmostEqual(a[name][[1, 2]].sum(), a['exact'][[1, 2]].sum())
            self.assertAlmostEqual(a[name][[3, 4]].sum(), a['exact'][[3, 4]].sum())
        self.assertGreater(a['same'][1], a['exact'][1])
        self.assertGreater(a['different'][3], a['exact'][3])

    def test_support_checks_relative_tilts_inside_a_count_set(self):
        self.assertTrue(study.unequal([0, 1, 1, 0], 0, Counter({1: 1}), Counter({2: 1}), 1))
        self.assertFalse(study.unequal([0, 1, 2, 0], 0, Counter({1: 1}), Counter({2: 1}), 1))


if __name__ == '__main__':
    unittest.main()
