import unittest
import numpy as np
from fractions import Fraction as F
from tools.E439_display_coordinates import display_points,repeat_rgb
class DisplayTests(unittest.TestCase):
    def test_offset_axis_scale(self):
        self.assertEqual(display_points([['101/10','203/10'],[11,21],[12,22]],[10,20,15,25],8),[(1,2),(8,8),(16,16)])
    def test_exact_half_tie_and_edges(self):
        self.assertEqual(display_points([[F(1,16),0],[1,1],[2,2]],[0,0,2,2],8),[(1,0),(8,8),(16,16)])
    def test_reject_bad_or_outside_point(self):
        for pts in [[[0,0],[1,1],[3,3]],[[0,0],[1,1],[1.5,1]],[[0,0],[1,1],[True,1]],[[0,0],[1,1]]]:
            with self.assertRaises(ValueError):display_points(pts,[0,0,2,2],8)
    def test_repeat_rgb_identity_blocks(self):
        a=np.arange(18,dtype=np.uint8).reshape(2,3,3);b=repeat_rgb(a,4);self.assertEqual(b.shape,(8,12,3))
        for y in range(2):
            for x in range(3):self.assertTrue(np.array_equal(b[y*4:y*4+4,x*4:x*4+4],np.broadcast_to(a[y,x],(4,4,3))))
    def test_reject_invalid_display_arrays_and_scale(self):
        for a,scale in [(np.zeros((2,3),dtype=np.uint8),8),(np.zeros((2,3,3),dtype=np.float32),8),(np.zeros((0,3,3),dtype=np.uint8),8),(np.zeros((2,3,3),dtype=np.uint8),True),(np.zeros((2,3,3),dtype=np.uint8),0)]:
            with self.assertRaises(ValueError):repeat_rgb(a,scale)
if __name__=='__main__':unittest.main()
