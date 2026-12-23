import unittest
from decimal import Decimal

from reproduce import compatible, profile, requirements, rows


class EvidenceTests(unittest.TestCase):
    def test_position_denominators(self):
        for row in rows("positions.csv"):
            self.assertLessEqual(int(row["line_final"]), int(row["token_final"]))
            self.assertLessEqual(int(row["token_final"]), int(row["total"]))

    def test_gains(self):
        data = rows("losses.csv")
        self.assertEqual(len(data), 4)
        for row in data:
            self.assertLess(Decimal(row["edge"]), Decimal(row["qy"]))
            self.assertLess(Decimal(row["qy"]), Decimal(row["context"]))

    def test_transition(self):
        self.assertTrue(compatible([3], [3], 8))
        self.assertTrue(compatible([3], [11], 8))
        self.assertTrue(compatible([3], [12], 8))
        self.assertFalse(compatible([3, 4], [5, 6], 8))

    def test_renaming_and_order(self):
        self.assertEqual(profile("aba"), profile("xyy"))
        self.assertNotEqual(profile("aba"), profile("xyz"))

    def test_separate_maxima(self):
        sample = [{"profile": "2", "p1": 1, "p2": 0},
                  {"profile": "1+1", "p1": 1, "p2": 2}]
        self.assertEqual(sum(requirements(sample).values()), 3)

    def test_panel_counts(self):
        data = rows("profiles.csv")
        counts = [sum(int(r[f"p{i}"]) for r in data) for i in range(1, 9)]
        self.assertEqual(counts, [11, 22, 18, 13, 9, 6, 5, 8])
        self.assertEqual(len(requirements(data)), len(data))
        self.assertEqual(sum(requirements(data).values()), 41)
