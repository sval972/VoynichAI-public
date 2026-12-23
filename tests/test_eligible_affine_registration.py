import unittest
import numpy as np
from src.imaging.eligible_affine_registration import select_candidates,eroded_support,features
class EligibleTests(unittest.TestCase):
    def test_filter_before_cap(self):
        rows=np.array([[0,0,1,0,100,0,-1],[0,1,1,0,90,0,-1],[1,0,1,0,2,0,-1],[1,1,1,0,1,0,-1]],dtype=float)
        mask=np.array([[False,True],[False,True]])
        self.assertEqual(select_candidates(rows,mask,2).tolist(),[2,3])
    def test_ties_and_cap(self):
        r=np.array([[1,1,1,0,2,0,-1],[0,1,1,0,2,0,-1],[0,0,1,0,2,0,-1]],dtype=float)
        self.assertEqual(select_candidates(r,np.ones((2,2),dtype=bool),2).tolist(),[2,1])
    def test_outside_empty(self):self.assertEqual(select_candidates(np.array([[8,8,1,0,1,0,-1]],dtype=float),np.ones((2,2),dtype=bool)).tolist(),[])
    def test_erosion(self):
        m=np.ones((5,5),dtype=bool);expected=np.zeros_like(m);expected[1:4,1:4]=True
        np.testing.assert_array_equal(eroded_support(m,1),expected)
    def test_erosion_zero(self):np.testing.assert_array_equal(eroded_support(np.ones((3,3),dtype=bool),0),np.ones((3,3),dtype=bool))
    def test_blank_features(self):
        p,d,r,s=features(np.full((64,64),128,dtype=np.uint8),np.ones((64,64),dtype=bool));self.assertEqual(p.shape,(0,2));self.assertEqual(d.shape,(0,128));self.assertEqual(r.shape,(0,7));self.assertEqual(s.shape,(0,))
    def test_bad_inputs(self):
        with self.assertRaises(ValueError):select_candidates(np.zeros((1,6)),np.ones((2,2),dtype=bool))
        with self.assertRaises(ValueError):features(np.zeros((2,2),dtype=np.uint8),np.ones((3,3),dtype=bool))
if __name__=='__main__':unittest.main()
