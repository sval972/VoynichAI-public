import unittest
import numpy as np
from tools.E446_partial_frames import annular_reference,invert_reference,warp768

class PartialFrameTests(unittest.TestCase):
    def test_involution(self):
        a=np.arange(256,dtype=np.uint8).reshape(16,16)
        np.testing.assert_array_equal(invert_reference(invert_reference(a)),a)
    def test_annulus_known_points(self):
        a=np.full((512,512),100,dtype=np.uint8);r=annular_reference(a)
        self.assertEqual(int(r[256,456]),155);self.assertEqual(int(r[256,256]),0);self.assertEqual(int(r[0,0]),0)
        self.assertEqual(int(invert_reference(r)[256,456]),100)
    def test_identity_warp(self):
        a=np.tile(np.arange(768,dtype=np.uint16)%256,(768,1)).astype(np.uint8)
        np.testing.assert_array_equal(warp768(a,[[1,0,0],[0,1,0]]),a)
    def test_translation(self):
        a=np.full((768,768),128,dtype=np.uint8);a[100,200]=255
        w=warp768(a,[[1,0,13],[0,1,7]])
        self.assertEqual(int(w[107,213]),255);self.assertEqual(int(w[100,200]),128)
    def test_reject_bad_input(self):
        for a in [np.zeros((512,511),dtype=np.uint8),np.zeros((512,512),dtype=float)]:
            with self.assertRaises(ValueError):annular_reference(a)
        with self.assertRaises(ValueError):invert_reference(np.zeros((2,2,3),dtype=np.uint8))

if __name__=='__main__':unittest.main()
