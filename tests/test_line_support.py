import unittest
import numpy as np
from PIL import Image
from src.imaging.line_support import validate_box,crop_exact,otsu_foreground,true_runs,segment_columns,source_intervals
class LineSupportTests(unittest.TestCase):
 def test_exact_half_open_crop(self):
  a=np.arange(36,dtype=np.uint8).reshape(6,6);im=Image.fromarray(a)
  np.testing.assert_array_equal(np.asarray(crop_exact(im,[1,2,4,5])),a[2:5,1:4])
 def test_box_rejects_padding(self):
  for b in [[-1,0,3,3],[0,0,7,3],[1,1,1,2],[0.,0,3,3]]:
   with self.assertRaises(ValueError):validate_box(b,(6,6))
 def test_bimodal_threshold(self):
  a=np.array([[20,20,220],[20,220,220]],dtype=np.uint8);f,t,d=otsu_foreground(Image.fromarray(a))
  self.assertEqual(t,20);self.assertFalse(d);np.testing.assert_array_equal(f,a==20)
 def test_constant_not_false_ink(self):
  for c in [0,128,255]:
   f,t,d=otsu_foreground(Image.new('L',(7,5),c));self.assertTrue(d);self.assertFalse(f.any());self.assertEqual(t,c)
 def test_runs_endpoints(self):
  self.assertEqual(true_runs(np.array([True,True,False,True],dtype=bool)),[(0,2),(3,4)])
  self.assertEqual(true_runs(np.zeros(0,dtype=bool)),[])
 def test_gap_inclusive_threshold(self):
  f=np.zeros((4,16),dtype=bool);f[:2,2:4]=True;f[:2,10:12]=True
  self.assertEqual(segment_columns(f,min_gap=6)['segments'],[[2,4],[10,12]])
  self.assertEqual(segment_columns(f,min_gap=7)['segments'],[[2,12]])
 def test_weak_column(self):
  f=np.zeros((4,8),dtype=bool);f[0,3]=True
  self.assertEqual(segment_columns(f)['segments'],[])
 def test_source_coordinate_mapping(self):
  self.assertEqual(source_intervals([[2,4],[10,12]],[100,200,116,204]),[[102,200,104,204],[110,200,112,204]])
  with self.assertRaises(ValueError):source_intervals([[2,17]],[100,200,116,204])
 def test_empty_mask(self):
  self.assertEqual(segment_columns(np.zeros((2,4),dtype=bool))['segments'],[])
 def test_monotone_gaps(self):
  f=np.zeros((3,32),dtype=bool);f[:2,[2,3,6,7,18,19,30]]=True
  ns=[len(segment_columns(f,min_gap=g)['segments']) for g in [2,5,12]]
  self.assertEqual(ns,sorted(ns,reverse=True))
if __name__=='__main__':unittest.main()