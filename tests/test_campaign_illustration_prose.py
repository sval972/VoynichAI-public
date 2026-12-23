import unittest
from tools.campaign_vessel_prose import check_view,permutations
from tools.campaign_zodiac_owners import arc,bearing
from tools.campaign_encoder_controls import decode_script


class ImageTextTests(unittest.TestCase):
    def test_wraparound_clock_and_unambiguous_script(self):
        self.assertAlmostEqual(bearing([0,-1],[0,0]),0)
        self.assertEqual(arc(357,4),7)
        self.assertEqual(decode_script("v"),"er")
        self.assertEqual(decode_script("x"),"ur")

    def test_cross_leaf_planted_prediction_and_count_preserving_null(self):
        rows=[dict(group=str(g),page=str(g),words=[word]*12,toes=k)
              for g in range(3) for k,word in ((0,"bar"),(1,"foo"))]
        options=list(permutations(rows))
        self.assertEqual(len(options),8)
        self.assertTrue(all(sum(x)==3 for x in options))
        result=check_view(rows)
        self.assertEqual(result["accuracy"],1.)
        self.assertEqual(result["exact_upper"],.25)
        self.assertFalse(result["passed"])
