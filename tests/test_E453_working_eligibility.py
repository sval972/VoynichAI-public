import unittest
import numpy as np
from tools.E453_working_eligibility import build_masks,grid
class WorkingEligibilityTests(unittest.TestCase):
    def test_identity(self):
        m=np.ones((12,12),dtype=bool);a,p=build_masks(m,[12,12],[12,12],[0,0,12,12],[[1,0,0],[0,1,0]],0)
        np.testing.assert_array_equal(a['source_raw_support'],m);np.testing.assert_array_equal(a['target_mask'],m);self.assertEqual(int(a['source_mask'].sum()),16)
    def test_empty(self):
        a,p=build_masks(np.zeros((12,12),dtype=bool),[12,12],[12,12],[0,0,12,12],[[1,0,0],[0,1,0]],3)
        self.assertFalse(a['target_mask'].any());self.assertEqual(p['target_dilation_radius_working'],[3,3])
    def test_target_offset(self):
        m=np.ones((12,12),dtype=bool);a,p=build_masks(m,[12,12],[12,12],[10,20,22,32],[[1,0,10],[0,1,20]],0)
        np.testing.assert_array_equal(a['target_raw_nominal_support'],m)
    def test_radius_ceiling(self):
        a,p=build_masks(np.ones((12,12),dtype=bool),[12,12],[6,6],[0,0,12,12],[[1,0,0],[0,1,0]],3)
        self.assertEqual(p['target_dilation_radius_working'],[2,2])
    def test_bad_geometry(self):
        with self.assertRaises(ValueError):build_masks(np.ones((12,12),dtype=bool),[12,12],[12,12],[0,0,12,12],[[0,0,0],[0,0,0]])
    def test_grid_order(self):np.testing.assert_array_equal(grid([2,2]),[[0,0],[1,0],[0,1],[1,1]])
if __name__=='__main__':unittest.main()
