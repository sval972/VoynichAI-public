import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.campaign_ownership_return_audit import audit
from tools.campaign_ownership_second import freeze


class SecondPacketTests(unittest.TestCase):
    def test_return_cannot_be_silently_replaced(self):
        with TemporaryDirectory(dir=Path(__file__).resolve().parents[1]) as tmp:
            target = Path(tmp) / "return.md"
            freeze(target, b"one\r\n")
            freeze(target, b"one\r\n")
            with self.assertRaises(ValueError):
                freeze(target, b"one\n")
            self.assertEqual(target.read_bytes(), b"one\r\n")

    def test_support_ceiling_and_blind_members(self):
        result = audit()
        self.assertEqual((result["completed"], result["single"], result["multiple"]), (16,5,11))
        self.assertEqual(result["complete_matched_sets_upper_bound"], 0)
        self.assertEqual((result["potential_pairs"], result["displayable_pairs"]), (3,1))
