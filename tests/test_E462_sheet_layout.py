import unittest
import numpy as np
from src.imaging.annotation_geometry import display_box
from tools.E462_sheet_layout import layout,sheet
class SheetTests(unittest.TestCase):
    def test_geometry_and_unmodified_pixels(self):
        sizes=[[[3,2],[6,4],[6,4]],[[4,3],[2,2],[2,2]]];p=layout([1,2],sizes);self.assertEqual(p['size'],[56,78]);rows=[]
        for i,s in enumerate(sizes):rows.append([np.full((h,w,3),30+i*20+j,dtype=np.uint8) for j,(w,h) in enumerate(s)])
        a=np.asarray(sheet([1,2],rows,p));self.assertTrue(np.array_equal(a[30:32,10:13],rows[0][0]));self.assertTrue(np.array_equal(a[64:67,10:14],rows[1][0]));self.assertTrue(np.all(a[77]==255))
    def test_bad_panel_refused(self):
        p=layout([1],[[[2,2],[2,2],[2,2]]]);a=np.zeros((3,3,3),dtype=np.uint8)
        with self.assertRaises(ValueError):sheet([1],[[a,a,a]],p)
if __name__=='__main__':unittest.main()
