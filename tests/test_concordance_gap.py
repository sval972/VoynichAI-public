import unittest

from tools.concordance_gap import bracket,near
from tools.concordance_dictionary import predict
from tools.john_concordance import manuscript


class TestConcordanceGap(unittest.TestCase):
    def test_rounded_local_rank_and_unique_anchor(self):
        self.assertEqual(near(5,2),3)
        target=[11,12,13,14,15]
        donor=["p","a","b","c","d","q"]
        self.assertEqual(bracket(target,2,donor,{11:"a",15:"d"}),(0,4,1,4,3))
        self.assertIsNone(bracket(target,2,donor,{11:"d",15:"a"}))
        self.assertIsNone(bracket(target,2,["p","a","a","d"],{11:"a",15:"d"}))

    def test_dictionary_abstains_on_ties_and_low_overlap(self):
        self.assertIsNone(predict({1,2},{"x":{1},"y":{2}}))
        self.assertIsNone(predict({1,2,3},{"x":{1}}))
        self.assertEqual(predict({1,2,3},{"x":{1,2},"y":{3}}),"x")

    def test_target_has_no_literal_export(self):
        with self.assertRaises(ValueError):
            manuscript("05",reveal=True)
