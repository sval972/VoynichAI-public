import io
import unittest
from zipfile import ZipFile

from tools.campaign_human_support import describe


class HumanTests(unittest.TestCase):
    def test_missing_and_repeated_excerpt(self):
        with ZipFile(io.BytesIO(), "w") as archive:
            archive.writestr("one.txt", b"a b\n\na b\n")
            rows = describe(b"text,group,specialist\none,group,NA\ntwo,group,0\n", archive)
            self.assertEqual((rows[0]["nonempty_lines"],rows[0]["whitespace_tokens"]), (2,4))
            self.assertIsNone(rows[0]["writer_id"])
            self.assertFalse(rows[1]["available"])
            self.assertEqual(rows[0]["specialist"],"NA")
