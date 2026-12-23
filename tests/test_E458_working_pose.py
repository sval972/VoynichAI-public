import unittest
import numpy as np
from tools.E458_working_pose import working_pose
from src.imaging.affine_frame_registration import original_frame_matrix
class WorkingPoseTests(unittest.TestCase):
    def test_offset_identity(self):np.testing.assert_array_equal(working_pose([[1,0,10],[0,1,20]],(4,4),(2,2),(4,4),(2,2),(10,20)),[[1,0,0],[0,1,0]])
    def test_center_scale(self):np.testing.assert_array_equal(working_pose([[2,0,0],[0,2,0]],(4,4),(2,2),(8,8),(4,4),(0,0)),[[2,0,.25],[0,2,.25]])
    def test_roundtrip(self):
        m=np.array([[1.2,.1,100],[-.1,.9,200]]);w=working_pose(m,(512,500),(256,250),(768,700),(384,350),(20,30));back=original_frame_matrix(w,(512,500),(256,250),(768,700),(384,350));back[:,2]+=[20,30];np.testing.assert_allclose(back,m,atol=1e-12,rtol=0)
    def test_bad_shape(self):
        with self.assertRaises(ValueError):working_pose([[1,2]],(2,2),(2,2),(2,2),(2,2),(0,0))
if __name__=='__main__':unittest.main()
