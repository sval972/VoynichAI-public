import unittest
from tools.E357_ink_components import gray_pixel,components,retain_counts
class InkComponents(unittest.TestCase):
    def test_empty(self):self.assertEqual(components(b'',0,0),[])
    def test_solid(self):self.assertEqual(components(bytes([1]*6),3,2),[dict(area=6,bbox=[0,0,3,2],pixels=list(range(6)))])
    def test_diagonal_connectivity(self):
        m=bytes([1,0,0,1]);self.assertEqual(len(components(m,2,2,4)),2);self.assertEqual(len(components(m,2,2,8)),1)
    def test_row_edge_not_wrapped(self):self.assertEqual(len(components(bytes([0,0,1,1,0,0]),3,2,4)),2)
    def test_box_and_area(self):self.assertEqual(components(bytes([0,1,1,0,0,1]),3,2,4)[0],dict(area=3,bbox=[1,0,3,2],pixels=[1,2,5]))
    def test_noise_retained(self):
        c=components(bytes([1,0,1]),3,1);r=retain_counts(c,2);self.assertEqual(r['filtered_component_count'],0);self.assertEqual(r['all_component_count'],2);self.assertEqual(r['all_components'],c)
    def test_nonmutation(self):m=bytearray([1,0,1]);old=bytes(m);components(m,3,1);self.assertEqual(bytes(m),old)
    def test_caps_refuse(self):
        for kwargs in (dict(max_pixels=1),dict(max_foreground=1),dict(max_components=1)):
            with self.assertRaises(RuntimeError):components(bytes([1,0,1]),3,1,4,**kwargs)
    def test_typed_inputs(self):
        for args in ((bytes([2]),1,1),(bytes([1]),True,1),(bytes([1]),1,1,5)):
            with self.assertRaises(ValueError):components(*args)
        with self.assertRaises(ValueError):retain_counts([],0)
        with self.assertRaises(ValueError):gray_pixel([True,0,0])
    def test_gray_and_threshold_boundary(self):
        self.assertEqual(gray_pixel((255,255,255)),255);self.assertEqual(gray_pixel((0,0,0)),0);self.assertEqual(gray_pixel((130,130,130)),130)
        self.assertTrue(gray_pixel((130,130,130))<=130);self.assertFalse(gray_pixel((131,131,131))<=130)
