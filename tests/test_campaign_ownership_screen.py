import unittest

from src.statistics.campaign_ownership_screen import score
from tools.campaign_ownership_design import derive


def example():
    blocks = {"A": [("I", (1,2), (3,4)), ("II", (5,6), (7,8))],
              "B": [("III", (9,10), (11,12)), ("IV", (13,14), (15,16))]}
    ratings = {(a,b):0 for forms in blocks.values() for _,hub,_ in forms for a in hub
               for _,_,companion in forms for b in companion}
    for forms in blocks.values():
        for _,a,b in forms:
            ratings[a[0],b[0]] = 2
    return blocks, ratings


class OwnershipTests(unittest.TestCase):
    def test_perfect_table_and_one_abstention(self):
        blocks, ratings = example()
        result = score(blocks, ratings)
        self.assertTrue(result["advances"])
        self.assertEqual(result["upper_tail"], 1/256)
        ratings[1,3] = None
        result = score(blocks, ratings)
        self.assertTrue(result["advances"])
        self.assertEqual(result["upper_tail"], 1/64)
        self.assertEqual(result["supported"], 3)
        self.assertIsNone(result["exchanges"]["A"])

    def test_wrong_objects_shared_owners_and_page_effect(self):
        blocks, ratings = example()
        for pair in ratings:
            ratings[pair] = 2
        tied = score(blocks, ratings)
        self.assertEqual(tied["upper_tail"], 1)
        self.assertFalse(tied["advances"])
        blocks, ratings = example()
        for pair in [(1,7), (5,3), (9,15), (13,11)]:
            ratings[pair] = 2
        result = score(blocks, ratings)
        self.assertEqual(result["upper_tail"], 1/256)
        self.assertFalse(result["advances"])
        self.assertEqual(result["individual_candidates"], [])

    def test_pending_and_absent_are_distinct(self):
        blocks, ratings = example()
        ratings = dict.fromkeys(ratings)
        self.assertFalse(score(blocks, ratings)["advances"])
        del ratings[1,3]
        with self.assertRaises(ValueError):
            score(blocks, ratings)

    def test_census_controls_reproduce(self):
        study = derive()
        self.assertEqual(len(study["cases"]), 16)
        self.assertEqual(study["matches"]["f101v.2"]["control"], "f101v.9")
        self.assertEqual(sum(v["lengths"][0] == v["lengths"][1] for v in study["matches"].values()), 6)
