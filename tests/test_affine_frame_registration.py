import unittest
import numpy as np
from src.imaging.affine_frame_registration import apply,cells,resized_frame_matrix,original_frame_matrix,mutual_matches,evaluate,features
def bundle(shift=0):
    a=np.asarray([(x*100+10+j,y*100+20+j) for y in range(4) for x in range(4) for j in range(8)],dtype=np.float64);cell,mask=cells(a,[400,400]);fi=np.flatnonzero(mask);ci=np.flatnonzero(~mask);b=a.copy();b[ci]+=shift
    return dict(matrix=np.array([[1,0,0],[0,1,0]],dtype=np.float64),source_points=a,target_points=b,matched_source=a,matched_target=b,fit_indices=fi,check_indices=ci,fit_inliers=np.ones(len(fi),dtype=np.uint8),source_cells=cell)
class RegistrationTests(unittest.TestCase):
    def test_known_affine_axis_and_translation(self):self.assertTrue(np.array_equal(apply([[2,3,7],[-1,4,11]],[[1,2],[3,4]]),[[15,18],[25,24]]))
    def test_pixel_center_resize(self):self.assertTrue(np.array_equal(resized_frame_matrix([400,200],[100,100]),[[.25,0,-.375],[0,.5,-.25],[0,0,1]]))
    def test_original_frame_conversion(self):self.assertTrue(np.allclose(original_frame_matrix([[1,0,0],[0,1,0]],[400,200],[100,100],[800,600],[100,100]),[[2,0,.5],[0,3,1]]))
    def test_partition_edges_and_checkerboard(self):
        c,m=cells(np.array([[0,0],[100,0],[399,399],[400,400],[0,100]],dtype=float),[400,400]);self.assertEqual(c.tolist(),[0,1,15,15,4]);self.assertEqual(m.tolist(),[True,False,True,True,False])
    def test_known_full_geometry_accepts(self):s,r=evaluate(bundle());self.assertEqual(s['status'],'ACCEPT_FIXED_AFFINE');self.assertEqual(s['check_p95_pixels'],0)
    def test_held_geometry_mismatch_refuses(self):s,r=evaluate(bundle(20));self.assertEqual(s['status'],'REFUSE_FIXED_AFFINE');self.assertTrue(s['gates']['at_least30_fit_inliers']);self.assertFalse(s['gates']['check_p95_at_most5'])
    def test_zero_descriptors_and_blank_features(self):
        a=np.zeros((0,128),np.float32);idx,dist=mutual_matches(a,a);self.assertEqual(idx.shape,(0,2));p,d=features(np.full((64,64),128,dtype=np.uint8));self.assertEqual(len(p),0)
    def test_invalid_input_refusal(self):
        for a in [np.zeros((8,8,3),dtype=np.uint8),np.zeros((8,8),dtype=float),np.zeros((0,8),dtype=np.uint8)]:
            with self.assertRaises(ValueError):features(a)
if __name__=='__main__':unittest.main()
