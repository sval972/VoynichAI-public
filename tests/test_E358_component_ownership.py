import copy,unittest
from tools.E358_component_ownership import ownership,parent_of_local
class Ownership(unittest.TestCase):
    def c(self,p):return dict(area=len(p),pixels=p)
    def test_single(self):self.assertEqual(ownership(self.c([0,1]),4,1,[0,2,4])['owner'],0)
    def test_majority_crossing(self):
        r=ownership(self.c([0,1,2]),4,1,[0,2,4]);self.assertEqual(r['counts'],[2,1]);self.assertEqual(r['owner'],0);self.assertTrue(r['crosses_cell_boundary'])
    def test_equal_halves_unknown(self):self.assertIsNone(ownership(self.c([0,2]),4,1,[0,2,4])['owner'])
    def test_multiway_no_majority(self):self.assertIsNone(ownership(self.c([0,1,2]),3,1,[0,1,2,3])['owner'])
    def test_lift_parent(self):self.assertEqual(parent_of_local(self.c([0,2]),2,2,2,4,2,[self.c([2,6,7])]),0)
    def test_ambiguous_parent_refuses(self):
        with self.assertRaises(ValueError):parent_of_local(self.c([0]),1,1,0,2,1,[self.c([0]),self.c([0,1])])
    def test_bad_pixel_or_tiling_refuses(self):
        for c,e in ((self.c([4]),[0,2,4]),(self.c([0]),[0,2,3])):
            with self.assertRaises(ValueError):ownership(c,4,1,e)
    def test_nonmutation(self):
        c=self.c([0,1,2]);before=copy.deepcopy(c);ownership(c,4,1,[0,2,4]);self.assertEqual(c,before)
