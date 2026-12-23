import math
import unittest

from tools import E1182 as base
from tools.E1187 import adjust, offset, roles, stop_logp


class TerminalStoppingTests(unittest.TestCase):
    def test_roles_from_remaining_count_match_reverse_stops(self):
        words = [['q', 'o'], ['a'], ['s', 'h'], ['d', 'y', 'o']]
        line = {'events': list(base.events(words)), 'supplied_tail_words': 3}
        expected = [False, False, False, True, True, True]
        self.assertEqual([last for _, _, _, last in roles(line)], expected)
        self.assertEqual(list(roles(line)), list(roles(line, True)))
        self.assertEqual(list(roles({'events': [], 'supplied_tail_words': 0})), [])

    def test_balanced_data_keeps_neutral_offset(self):
        for audit in (False, True):
            self.assertAlmostEqual(offset([(0.25, 5, 20), (0.75, 15, 20)], audit), 0)

    def test_opposing_one_sided_cells_have_finite_offsets(self):
        for audit in (False, True):
            up = offset([(0.5, 10, 10)], audit)
            down = offset([(0.5, 0, 10)], audit)
            self.assertGreater(up, 0)
            self.assertAlmostEqual(up, -down)
            self.assertAlmostEqual(up / 2, 10 * (1 - adjust(0.5, up)))
            self.assertAlmostEqual(up, offset([(0.5, 10, 10)], not audit))

    def test_each_adjusted_length_law_normalizes_with_forced_end(self):
        for delta in (-5, 0, 5):
            residual = 1.
            probabilities = []
            for p in (0.2, 0.2, 0.5, 0.9):
                stop = math.exp(stop_logp(p, delta, True, False))
                keep = math.exp(stop_logp(p, delta, False, True))
                self.assertAlmostEqual(stop + keep, 1)
                probabilities.append(residual * stop)
                residual *= keep
            self.assertAlmostEqual(math.fsum([*probabilities, residual]), 1)
