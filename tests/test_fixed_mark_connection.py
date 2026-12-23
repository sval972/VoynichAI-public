import unittest
import numpy as np
from PIL import Image
from src.imaging.fixed_mark_connection import seed_boxes,compute,contact_sheet

class Cases(unittest.TestCase):
    def test_seed_rounding(self):self.assertEqual(seed_boxes(7,9),dict(U=[1,0,6,5],L=[0,5,3,9],R=[4,5,7,9]))
    def test_synthetic_gap(self):
        a=np.full((10,10,3),200,dtype=np.uint8);a[2,3]=80;a[8,1:9]=80;_,result=compute(a);self.assertEqual(result['deltas_gray'],{'4':120,'8':120})
    def test_flat(self):self.assertEqual(compute(np.full((10,10,3),200,dtype=np.uint8))[1]['deltas_gray'],{'4':0,'8':0})
    def test_input_unchanged_and_float_refused(self):
        a=np.arange(300,dtype=np.uint8).reshape(10,10,3);before=a.copy();compute(a);self.assertTrue(np.array_equal(a,before))
        with self.assertRaises(ValueError):compute(a.astype(float))
    def test_degenerate_seed_not_repaired(self):
        r=compute(np.zeros((1,1,3),dtype=np.uint8))[1];self.assertEqual({tuple(s['point']) for s in r['seeds'].values()},{(0,0)})
    def test_raw_panel_pixels(self):
        a=np.arange(300,dtype=np.uint8).reshape(10,10,3);r=compute(a)[1];image,positions=contact_sheet([dict(page='test',annotation_id='1',original=Image.fromarray(a),result=r)]);box=positions[0]['raw_display_box'];pixels=image.load()
        for y in range(40):
            for x in range(40):self.assertEqual(pixels[box[0]+x,box[1]+y],tuple(int(v) for v in a[y//4,x//4]))

if __name__=='__main__':unittest.main()
