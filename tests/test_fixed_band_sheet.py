import unittest
import numpy as np
from PIL import Image
from src.imaging.fixed_band_sheet import make_sheet
class Cases(unittest.TestCase):
    def entries(self):return [dict(label='A',view=np.arange(6,dtype=np.uint8).reshape(2,3)),dict(label='B',view=np.arange(12,dtype=np.uint8).reshape(3,4)),dict(label='C refused',view=None)]
    def test_exact_rotation_repeats(self):
        entries=self.entries();sheet,p=make_sheet(entries,2,'T');expected=np.repeat(np.repeat(np.asarray(Image.fromarray(entries[0]['view']).transpose(Image.Transpose.ROTATE_270)),2,0),2,1);self.assertTrue(np.array_equal(np.asarray(sheet.crop(p[0]['panel_box']))[:,:,0],expected))
    def test_refused_placeholder_blank(self):sheet,p=make_sheet(self.entries(),1,'T');self.assertIsNone(p[2]['panel_box']);self.assertTrue(np.all(np.asarray(sheet.crop(p[2]['cell_box']))==255))
    def test_data_unchanged(self):entries=self.entries();before=entries[0]['view'].copy();make_sheet(entries,1,'T');self.assertTrue(np.array_equal(entries[0]['view'],before))
    def test_order_fixed(self):sheet,p=make_sheet(self.entries(),1,'T');self.assertEqual([r['label'] for r in p],['A','B','C refused'])
if __name__=='__main__':unittest.main()
