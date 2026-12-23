import unittest
import numpy as np
from PIL import Image
from src.imaging.mapped_context_view import enclosing_box,fixed_interval,compare_sheet
I=[[1,0,0],[0,1,0]]
class Cases(unittest.TestCase):
    def test_identity_edges(self):self.assertEqual(enclosing_box([10,20,30,40],I,100,100)['containing_pixel_box'],[10,20,30,40])
    def test_fractional_translation(self):self.assertEqual(enclosing_box([10,20,30,40],[[1,0,.25],[0,1,-.25]],100,100)['containing_pixel_box'],[10,19,31,40])
    def test_quarter_turn_edges(self):self.assertEqual(enclosing_box([10,20,30,40],[[0,-1,99],[1,0,0]],100,100)['containing_pixel_box'],[60,10,80,30])
    def test_no_clipping(self):
        with self.assertRaises(ValueError):enclosing_box([0,0,10,10],[[1,0,-1],[0,1,0]],100,100)
    def test_interval_scalar(self):
        a=np.array([[0,100,101,200,300,65535]],np.uint16);self.assertEqual(fixed_interval(a,100,300).tolist(),[[0,0,1,127,255,255]])
    def test_raw_unchanged(self):
        a=np.array([[0,100,65535]],np.uint16);copy=a.copy();fixed_interval(a,100,300);self.assertTrue(np.array_equal(a,copy))
    def test_flat_interval_refuses(self):
        with self.assertRaises(ValueError):fixed_interval(np.zeros((1,1),np.uint16),1,1)
    def test_rotation_and_exact_repeat(self):
        source=Image.new('RGB',(2,3),'red');raw=np.arange(6,dtype=np.uint8).reshape(2,3);sheet,meta=compare_sheet(source,raw,2,2,'T');b=meta['optical_display_box'];panel=np.asarray(sheet.crop(b));expected=np.repeat(np.repeat(np.asarray(Image.fromarray(raw).transpose(Image.Transpose.ROTATE_270)),2,0),2,1);self.assertTrue(np.array_equal(panel[:,:,0],expected))
    def test_source_panel_exact(self):
        a=np.array([[[1,2,3],[4,5,6]]],np.uint8);sheet,meta=compare_sheet(Image.fromarray(a),np.arange(6,dtype=np.uint8).reshape(2,3),4,2,'T');self.assertTrue(np.array_equal(np.asarray(sheet.crop(meta['source_display_box'])),np.repeat(np.repeat(a,4,0),4,1)))
    def test_unsupported_factors_refuse(self):
        with self.assertRaises(ValueError):compare_sheet(Image.new('RGB',(2,2)),np.zeros((2,2),np.uint8),3,2,'T')
if __name__=='__main__':unittest.main()
