from collections import Counter
from itertools import pairwise, permutations
import unittest

from src.statistics.campaign_order import fine_tables, matched_current, mutual_information, order_features


class OrderTests(unittest.TestCase):
    def test_expected_tables_against_every_permutation(self):
        line = ["q","ya","ay","ya"]
        real, expected = fine_tables(line)
        brute = Counter()
        for perm in permutations(line):
            brute.update((x[-1],y[0]) for x,y in pairwise(perm))
        self.assertEqual(real.total(),3)
        for key in set(brute)|set(expected):
            self.assertAlmostEqual(brute[key]/24,expected[key])
        self.assertGreaterEqual(mutual_information(expected),0)

    def test_frozen_endpoints_and_alternative_distance(self):
        self.assertEqual(matched_current(["a","qy","q","y"],"IT"),(0,2))
        rows = [dict(page="p",group="g",ordinal=i,words=[w]*3) for i,w in enumerate(["aaa","b","b"])]
        s,n = order_features(rows,"ZL")
        self.assertEqual(s[21],3)
        self.assertEqual(s[20],0)
        self.assertEqual(n["donor_line_triples"],1)
