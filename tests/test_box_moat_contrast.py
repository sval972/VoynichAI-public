import unittest
import numpy as np
from src.imaging.box_moat_contrast import luma,routes,measure

class Cases(unittest.TestCase):
    def test_black_core(self):
        a=np.full((30,30),256*200,dtype=np.int32);a[6:9,5:8]=256*50
        self.assertEqual(measure(a,[5,6,8,9])['moat_minus_core_gray'],150)
    def test_constant(self):self.assertEqual(measure(np.full((9,9),123,dtype=np.int32),[3,3,6,6])['moat_minus_core_gray'],0)
    def test_gradient(self):self.assertEqual(measure(np.add.outer(np.arange(15),np.arange(15)),[5,5,8,8])['moat_minus_core_gray'],0)
    def test_mirrors(self):self.assertEqual(routes([3,4,6,8],20,30),dict(H_MINUS_Y=[3,4,6,8],UNFLIPPED_Y=[3,22,6,26],MIRROR_X=[14,4,17,8],MIRROR_X_UNFLIPPED_Y=[14,22,17,26]))
    def test_rgb(self):self.assertEqual(luma(np.array([[[255,0,0],[0,255,0],[0,0,255]]],dtype=np.uint8)).tolist(),[[19635,38250,7395]])
    def test_border_refused(self):
        with self.assertRaises(ValueError):measure(np.zeros((9,9),dtype=np.int32),[0,0,2,2])
    def test_non_integer_refused(self):
        with self.assertRaises(ValueError):measure(np.zeros((9,9)),[3,3,6,6])
    def test_rgb_type_refused(self):
        with self.assertRaises(ValueError):luma(np.ones((9,9,3)))
    def test_shift_invariance(self):
        a=np.arange(225,dtype=np.int32).reshape(15,15);self.assertEqual(measure(a,[5,5,8,8])['moat_minus_core_gray'],measure(a+700,[5,5,8,8])['moat_minus_core_gray'])
    def test_local_ambiguity(self):
        a=np.full((30,30),256*200,dtype=np.int32)
        for box in routes([5,6,8,9],30,30).values():a[box[1]:box[3],box[0]:box[2]]=0
        scores=[measure(a,b)['moat_minus_core_gray'] for b in routes([5,6,8,9],30,30).values()]
        self.assertEqual(len(set(scores)),1)

if __name__=='__main__':unittest.main()
