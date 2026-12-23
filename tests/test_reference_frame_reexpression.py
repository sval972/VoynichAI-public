import unittest
import numpy as np
from src.imaging.reference_frame_reexpression import reexpress
from src.imaging.local_frame_support import local_support
from src.imaging.affine_frame_registration import apply
class Cases(unittest.TestCase):
    def test_translation_and_exact_center(self):
        matrix,points=reexpress([[1,0,4],[0,1,5]],[[2,0,10],[0,3,20]],[[0,0]],[200,400],[100,100]);self.assertTrue(np.array_equal(matrix,[[2,0,18],[0,3,35]]));self.assertTrue(np.array_equal(points,[[11,24.5]]))
    def test_anisotropic_frame_not_average_scale(self):
        _,points=reexpress([[1,0,0],[0,1,0]],[[0,-2,100],[3,0,200]],[[10,20]],[600,200],[100,100]);self.assertTrue(np.array_equal(points,[[19,387.5]]))
    def test_local_zero_error_under_two_maps(self):
        source=np.array([[40,40],[60,40],[40,60],[60,60]]*2,float);a=np.array([[1.2,.1,4],[.05,.9,5]]);b=np.array([[.4,.02,100],[-.01,.6,200]]);reference=apply(a,source);working=(reference+.5)*.5-.5;combined,observed=reexpress(a,b,working,[400,200],[200,100]);center=apply(b,apply(a,[[50,50]]))[0];r=local_support(source,observed,np.arange(8),combined,[100,100],[100,100],[2972,3766],[2972,3766],center);self.assertEqual(r['status'],'PASS_LOCAL_CONTEXT_LOCATION_SUPPORT');self.assertLess(r['max_primary_pixels'],1e-10)
    def test_invalid_matrix_refused(self):
        with self.assertRaises(ValueError):reexpress([[1,0],[0,1]],[[1,0,0],[0,1,0]],[[0,0]],[1,1],[1,1])
if __name__=='__main__':unittest.main()
