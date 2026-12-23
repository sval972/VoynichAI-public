import unittest

import numpy as np

from tools import E1203 as study


class PositionClockTests(unittest.TestCase):
    def test_literal_clock_counts_the_prefix_and_resets_at_stop(self):
        events = list(study.base.events([['q'], ['ch', 'a', 'cth', 'i'], ['a', 'i', 'o']]))
        expected = [(1, 1), (2, 3), (3, 4), (4, 7), (1, 1), (2, 2), (3, 3)]
        for audit in (False, True):
            self.assertEqual([item[1:] for item in study.clocks(events, audit)], expected)

    def test_same_fitting_targets_and_normalized_tables(self):
        events = list(study.base.events([['q'], ['ch', 'a', 'd', 'o', 'y'], ['a', 'i', 'o']]))
        line = dict(clocks=list(study.clocks(events, False)))
        for audit in (False, True):
            _, tables, _, counts = study.fit([line], audit)
            self.assertEqual(counts.sum(), 8)
            np.testing.assert_equal(counts[0].sum(axis=0), counts[1].sum(axis=0))
            self.assertFalse(np.array_equal(counts[0], counts[1]))
            np.testing.assert_allclose(tables.sum(axis=4), 1)

    def test_clock_advance_never_uses_the_target_unit_length(self):
        for tail in (['ch', 'a', 'o'], ['ch', 'a', 'cth']):
            events = list(study.base.events([['q'], tail]))
            self.assertEqual(list(study.clocks(events, False))[-1][1:], (3, 4))

    def test_requires_a_clock_to_beat_the_pooled_model(self):
        win = dict(mean=.02, low=.01, high=.03)
        loss = dict(mean=-.02, low=-.03, high=-.01)
        grouped = dict(grouped_minus_literal=win, grouped_minus_pooled=win, literal_minus_pooled=loss)
        literal = dict(grouped_minus_literal=loss, grouped_minus_pooled=loss, literal_minus_pooled=win)
        self.assertEqual(study.decision(dict(ZL=grouped, IT=grouped)), 'GROUPED_ADVANTAGE')
        self.assertEqual(study.decision(dict(ZL=literal, IT=literal)), 'LITERAL_ADVANTAGE')
        self.assertEqual(study.decision(dict(ZL=grouped, IT=literal)), 'UNRESOLVED')
        self.assertEqual(study.decision(dict(ZL=grouped, IT=dict(grouped, grouped_minus_pooled=loss))), 'UNRESOLVED')
