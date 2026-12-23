import unittest
from tools.E397_source_frame import source_frame,retains_source_truth
class SourceFrameTests(unittest.TestCase):
    def test_interior_missing(self):
        d=source_frame([[(0,0),(1,0),(2,0)]],[(0,0),(2,0)]);self.assertTrue(d['declared_geometry_eligible']);self.assertEqual(d['source_union_symmetric_difference'],1)
    def test_left_edge_removed(self):
        d=source_frame([[(0,0),(1,0),(2,0)]],[(1,0),(2,0)]);self.assertFalse(d['declared_geometry_eligible']);self.assertEqual(d['source_layers_in_observed_frame'],[[[-1,0],[0,0],[1,0]]])
    def test_right_edge_removed(self):
        self.assertFalse(source_frame([[(0,0),(1,0),(2,0)]],[(0,0),(1,0)])['declared_geometry_eligible'])
    def test_top_removed(self):
        d=source_frame([[(0,0),(0,1)]],[(0,1)]);self.assertFalse(d['declared_geometry_eligible']);self.assertEqual(d['observed_origin'],[0,1])
    def test_added_below_and_shared(self):
        d=source_frame([[(0,0),(1,0)],[(1,0),(2,0)]],[(0,0),(1,0),(2,0),(0,1)]);self.assertTrue(d['declared_geometry_eligible']);self.assertEqual(d['source_union_symmetric_difference'],1)
    def test_noncanonical(self):
        with self.assertRaises(ValueError):source_frame([[(4,5)]],[(4,5)])
    def test_truth_order(self):
        units=[[{'label':'a','points':[(0,0)]},{'label':'b','points':[(1,0)]}]]
        self.assertTrue(retains_source_truth(units,['a','b'],[[(0,0)],[(1,0)]]));self.assertFalse(retains_source_truth(units,['b','a'],[[(1,0)],[(0,0)]]))
    def test_repeat_units_not_merged(self):
        self.assertFalse(retains_source_truth([[{'label':'a','points':[(0,0),(1,0)]}]],['a','a'],[[(0,0)],[(1,0)]]))
    def test_alternative_retained(self):
        units=[[{'label':'b','points':[(0,0)]}],[{'label':'a','points':[(0,0)]}]];self.assertTrue(retains_source_truth(units,['a'],[[(0,0)]]))
    def test_each_layer_top_alignment(self):
        self.assertFalse(source_frame([[(0,0)],[(1,1)]],[(0,0),(1,1)])['declared_geometry_eligible'])
if __name__=='__main__':unittest.main()
