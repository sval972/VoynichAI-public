from collections import Counter
import unittest

import numpy as np

from tools import E1213 as study


class WordEdgePositionTests(unittest.TestCase):
    def events(self, lengths):
        return [(('a', 'd', 'y'), age, age == length) for length in lengths for age in range(1, length + 1)]

    def test_clocks_reset_at_every_word(self):
        events = self.events((1, 2, 6, 4))
        expected = [(1, 1), (1, 2), (2, 1), (1, 6), (2, 5), (3, 4), (4, 3), (5, 2), (6, 1),
                    (1, 4), (2, 3), (3, 2), (4, 1)]
        for audit in (False, True):
            self.assertEqual([(a, b) for _, a, b in study.clocks(events, audit)], expected)

    def test_window_is_symmetric_by_length_and_keeps_centers_for_fitting(self):
        for length in range(1, 16):
            clocks = study.clocks(self.events((length,)), False)
            pairs = [(a, b) for _, a, b in clocks if study.matched.eligible(a, b)]
            self.assertEqual(Counter(a for a, _ in pairs), Counter(b for _, b in pairs))
        center = study.clocks(self.events((5,)), True)
        self.assertEqual([(a, b) for _, a, b in center if study.matched.eligible(a, b)], [(3, 3)])
        row = dict(source_index=0, group='g', locus='g.1', events=self.events((5,)), clocks=center)
        model = study.matched.fit([row], False)
        self.assertEqual(study.matched.score(row, model, False)['shifted'], 0)

    def test_exact_same_fit_event_census_for_both_clocks(self):
        fitting = [dict(clocks=study.clocks(self.events((5, 6, 7, 12, 14)), False))]
        for audit in (False, True):
            _, counts = study.matched.cubes(fitting, audit)
            self.assertGreater(int(counts[0].sum()), 0)
            self.assertTrue(np.array_equal(counts[0].sum(axis=0), counts[1].sum(axis=0)))

    def test_model_labels_and_decision(self):
        good = dict(mean=.01, low=.003, high=.02)
        negative = dict(mean=-.01, low=-.02, high=-.003)
        start = dict(start_minus_end=good, start_minus_pooled=good, end_minus_pooled=good)
        end = dict(start, start_minus_end=negative)
        self.assertEqual(study.decide({'ZL': start, 'IT': start}), 'START_ADVANTAGE')
        self.assertEqual(study.decide({'ZL': end, 'IT': end}), 'END_ADVANTAGE')
        self.assertEqual(study.decide({'ZL': start, 'IT': end}), 'UNRESOLVED')
