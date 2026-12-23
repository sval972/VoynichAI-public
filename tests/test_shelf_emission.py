import math
import unittest

from tools import E1183 as study


class ShelfEmissionTests(unittest.TestCase):
    def setUp(self):
        samples = [('aaaq', 30), ('daaaq', 5), ('daao', 30), ('qaaao', 30)]
        self.lines = []
        for word, n in samples:
            for _ in range(n):
                words = [['q'], list(word), ['q']]
                self.lines.append(dict(events=list(study.base.events(words))))

    def test_third_back_history_uses_only_emitted_prefix(self):
        trace = list(study.histories(self.lines[0]))
        self.assertEqual(trace, list(study.histories(self.lines[0], True)))
        self.assertEqual(trace[3], (('a', 'a', 'q'), 4, True, ('a', 'a', 'a')))
        self.assertIsNone(trace[-1][-1])

    def test_distinct_predictions_for_extra_context_and_age(self):
        model = study.fit(self.lines)
        cell = ('a', 'a', 'q')
        p4, _ = study.factors(model, cell, 4, ('a', 'a', 'a'))
        p5, _ = study.factors(model, cell, 5, ('a', 'a', 'a'))
        d4, _ = study.factors(model, cell, 4, ('d', 'a', 'a'))
        self.assertEqual(p4[:2], p5[:2])
        self.assertGreater(p4[2], p5[2] + 0.4)
        self.assertEqual(p4[0], d4[0])
        self.assertGreater(p4[1], d4[1] + 0.3)

    def test_independent_exact_factors_normalize_and_share_stops(self):
        model = study.fit(self.lines)
        reference = study.fit(self.lines, True)
        self.assertEqual(model['counts'], reference['counts'])
        self.assertEqual(model['by_age'], reference['by_age'])
        for previous, age in [(('a', 'a', 'a'), 4), (('a', 'a', 'a'), 5), (('m', 'n', 'g'), 8)]:
            rows = []
            for glyph in study.base.UNITS:
                cell = (*previous[1:], glyph)
                observed, stop = study.factors(model, cell, age, previous)
                expected, stop_exact = study.factors(reference, cell, age, previous, True)
                for a, b in zip(observed, expected):
                    self.assertAlmostEqual(a, b, places=14)
                self.assertAlmostEqual(stop, stop_exact, places=14)
                rows.append(observed)
            for column in zip(*rows):
                self.assertAlmostEqual(math.fsum(column), 1.)

    def test_empty_rows_and_early_ages_return_parent(self):
        model = study.fit(self.lines)
        self.assertEqual(len(set(study.factors(model, ('n', 'g', 'a'), 8, ('m', 'n', 'g'))[0])), 1)
        for age in (1, 2, 3):
            self.assertEqual(len(set(study.factors(model, ('a', 'a', 'q'), age, None)[0])), 1)
        self.assertEqual(study.factors(model, ('a', 'a', 'q'), 65, ('a', 'a', 'a'))[1], 1.)


if __name__ == '__main__':
    unittest.main()
