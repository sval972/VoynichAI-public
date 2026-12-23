import unittest
import numpy as np
from src.imaging.minimax_pixel_path import minimax_path,darkest_seed

class Cases(unittest.TestCase):
    def test_flat(self):self.assertEqual(minimax_path(np.full((3,4),80,dtype=np.int32),[0,0],[3,2])['bottleneck'],80)
    def test_gap(self):self.assertEqual(minimax_path(np.array([[80,200,80]],dtype=np.int32),[0,0],[2,0])['bottleneck'],200)
    def test_bridge(self):self.assertEqual(minimax_path(np.array([[80,90,80]],dtype=np.int32),[0,0],[2,0])['bottleneck'],90)
    def test_diagonal(self):
        a=np.array([[50,200],[200,50]],dtype=np.int32);self.assertEqual(minimax_path(a,[0,0],[1,1],4)['bottleneck'],200);self.assertEqual(minimax_path(a,[0,0],[1,1],8)['bottleneck'],50)
    def test_same_point(self):self.assertEqual(minimax_path(np.array([[20]],dtype=np.int32),[0,0],[0,0])['path'],[[0,0]])
    def test_outside(self):
        with self.assertRaises(ValueError):minimax_path(np.zeros((2,3),dtype=np.int32),[-1,0],[1,1])
    def test_negative(self):
        with self.assertRaises(ValueError):minimax_path(np.array([[-1,0]],dtype=np.int32),[0,0],[1,0])
    def test_float(self):
        with self.assertRaises(ValueError):minimax_path(np.zeros((2,3)),[0,0],[1,1])
    def test_seed_tie(self):self.assertEqual(darkest_seed(np.zeros((4,5),dtype=np.int32),[1,2,4,4])['point'],[1,2])
    def test_seed_box_refusal(self):
        with self.assertRaises(ValueError):darkest_seed(np.zeros((4,5),dtype=np.int32),[.5,0,4,4])
    def test_erased_bridge_nonidentifiability(self):
        absent=np.array([[40,200,40]],dtype=np.int32);erased=absent.copy();self.assertEqual(minimax_path(absent,[0,0],[2,0]),minimax_path(erased,[0,0],[2,0]))
    def test_nonlocal_route(self):
        a=np.array([[40,200,40],[40,40,40]],dtype=np.int32);p=minimax_path(a,[0,0],[2,0]);self.assertEqual(p['bottleneck'],40);self.assertIn([1,1],p['path'])

if __name__=='__main__':unittest.main()
