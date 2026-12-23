import unittest

from src.statistics.campaign_ring_screen import grade_phase


class RingTests(unittest.TestCase):
    def test_joint_direction_matched_controls_and_cluster_resolution(self):
        rows = [(i, i%3, i%4, "J", "G") for i in range(7)]
        checks = [(v,v) for v in "JJJGGG"]
        perfect = grade_phase("discovery",rows,checks)
        self.assertTrue(perfect["passes"])
        self.assertEqual((perfect["upper_tail_count"],perfect["permutations"]),(1,16))
        self.assertFalse(grade_phase("discovery",[(i,b,0,x,y) for i,b,_,x,y in rows],checks)["passes"])
        unresolved = grade_phase("discovery",[(i,b,c,None,"G") for i,b,c,_,_ in rows],checks)
        self.assertEqual(unresolved["counts"]["missing"],7)
        self.assertEqual(unresolved["counts"]["tied"],0)
        self.assertFalse(unresolved["passes"])

    def test_transfer_deduplication_and_checks(self):
        rows = [(i,"page",i,"J","G") for i in range(6)]
        checks = [(v,v) for v in "JJJGGG"]
        self.assertTrue(grade_phase("transfer",rows,checks)["passes"])
        self.assertFalse(grade_phase("transfer",rows,checks[:4]+[("G",None)]*2)["passes"])
        with self.assertRaises(ValueError):
            grade_phase("transfer",[(i,b,0,x,y) for i,b,_,x,y in rows],checks)
