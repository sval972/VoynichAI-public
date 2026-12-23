import unittest
import numpy as np,cv2
from tools.E453_mask_audit import rectangular_morphology
class MaskAuditTests(unittest.TestCase):
    def test_exhaustive_3square_masks(self):
        for value in range(512):
            m=np.array([(value>>i)&1 for i in range(9)],dtype=np.uint8).reshape(3,3)
            for erosion in [False,True]:
                actual=(cv2.erode if erosion else cv2.dilate)(m,np.ones((3,3),dtype=np.uint8),borderType=cv2.BORDER_CONSTANT,borderValue=0).astype(bool)
                np.testing.assert_array_equal(rectangular_morphology(m.astype(bool),1,1,erosion),actual)
    def test_zero_radius(self):
        m=np.array([[True,False],[False,True]])
        for erosion in [False,True]:np.testing.assert_array_equal(rectangular_morphology(m,0,0,erosion),m)
if __name__=='__main__':unittest.main()
