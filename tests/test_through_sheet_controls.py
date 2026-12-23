import unittest

from tools.pigment_registration import CONTROLS, HELD, register
from tools.through_sheet_controls import MARKS, evaluate


class SheetRegistrationTests(unittest.TestCase):
    def test_local_match_gate(self):
        pairs = [evaluate(a, b) for a in MARKS for b in MARKS]
        self.assertEqual(len(pairs), 16)
        self.assertFalse(any(p["accepted"] for p in pairs))

    def test_held_coordinate_errors_and_impossible_cutoff(self):
        true = [register(a, a) for a in HELD]
        wrong = [register(a, b) for a in CONTROLS for b in CONTROLS
                 if a != b and (a in HELD or b in HELD)]
        self.assertEqual(len(wrong), 44)
        self.assertEqual(sum(p["error"] <= .015 for p in true), 3)
        self.assertEqual(sum(p["accepted"] for p in true + wrong), 0)
        self.assertGreater(max(p["correlation"] for p in wrong), max(p["correlation"] for p in true))
