import unittest
from itertools import permutations

from tools.bath_route_opportunity import poem_orders, sections


class BathAdmissionTests(unittest.TestCase):
    def test_requires_complete_boundaries(self):
        rows = [(1, False, True), (2, True, False), (3, True, True),
                (4, True, False), (6, False, True), (7, True, False)]
        self.assertEqual(sections(rows), {(3,), (4, 6)})

    def test_repetition_positions_in_printed_couplets(self):
        lengths = [15, 11, 13, 13, 12, 11]
        survivors = []
        for order in permutations(range(6)):
            offset = 0
            et = []
            for couplet in order:
                if couplet == 3:
                    et.extend(offset + k for k in (1, 3, 6))
                if couplet == 5:
                    et.append(offset + 4)
                offset += lengths[couplet]
            if et == [40, 42, 45, 68]:
                survivors.append(order)
        self.assertIn(tuple(range(6)), survivors)
        self.assertEqual(len(survivors), 6)
        self.assertEqual(poem_orders(), len(survivors))
