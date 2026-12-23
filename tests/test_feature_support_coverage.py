import unittest
import numpy as np
from src.imaging.feature_support_coverage import support,membership,original_points
class SupportTests(unittest.TestCase):
    def test_threshold(self):np.testing.assert_array_equal(support(np.array([[0,16,17,255]],dtype=np.uint8)),[[False,False,True,True]])
    def test_half_ties(self):
        m=np.array([[False,True],[True,False]]);r,v=membership([[-.5,0],[.5,0],[1.5,0],[-.50001,0]],m)
        self.assertEqual(r.tolist(),[False,True,False,False]);self.assertEqual(v.tolist(),[True,True,False,False])
    def test_empty(self):self.assertEqual(len(membership(np.empty((0,2)),np.zeros((2,2),dtype=bool))[0]),0)
    def test_centers(self):np.testing.assert_array_equal(original_points([[0,0],[1,1]],(4,6),(2,2),(10,20)),[[10.5,21],[12.5,24]])
    def test_negative(self):
        for p in [[[float('nan'),0]],[[1,2,3]]]:
            with self.assertRaises(ValueError):membership(p,np.zeros((2,2),dtype=bool))
    def test_bad_support(self):
        with self.assertRaises(ValueError):support(np.zeros((2,2),dtype=float))
        with self.assertRaises(ValueError):membership([[0,0]],np.zeros((2,2),dtype=np.uint8))
if __name__=='__main__':unittest.main()
