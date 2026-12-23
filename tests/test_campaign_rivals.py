from itertools import product
import unittest
from src.statistics.campaign_rivals import CoordinateCode, Grille
from src.statistics.naibbe_table_audit import ACTIVE


class RivalTests(unittest.TestCase):
    def test_exhaustive_pair_roundtrip(self):
        for code in (CoordinateCode(),CoordinateCode(77)):
            for a,b in product(ACTIVE,repeat=2):
                self.assertEqual(code.decode(code.line(a+b)[0]),a+b)
            with self.assertRaises(ValueError):
                code.decode("yy")
        self.assertNotEqual(CoordinateCode().codes,CoordinateCode(77).codes)

    def test_generated_from_scratch_and_reproducible(self):
        g,h=Grille(42),Grille(42)
        for _ in range(4):
            words=g.line()
            self.assertEqual(words,h.line())
            self.assertGreaterEqual(len(" ".join(words)),55)
            self.assertLess(len(" ".join(words[:-1])),55)
        g.new_page()
        self.assertNotEqual(g.cells,h.cells)
