import unittest
from PIL import Image
from src.corpus.table_grid_geometry import grid_geometry as f
class Tests(unittest.TestCase):
    def test_empty(self):self.assertEqual(f(Image.new('RGB',(10,10),'white'),(0,0,10,10),8,8)['horizontal_lines'],[])
    def test_single(self):
        im=Image.new('RGB',(10,10),'white')
        for x in range(10):im.putpixel((x,2),(0,0,0))
        self.assertEqual(f(im,(0,0,10,10),8,8)['horizontal_lines'],[dict(start=2,end=3,center=2)])
    def test_thick_group(self):
        im=Image.new('RGB',(10,10),'white')
        for y in range(10):
            for x in [2,3]:im.putpixel((x,y),(0,0,0))
        self.assertEqual(f(im,(0,0,10,10),8,8)['vertical_lines'][0]['center'],2.5)
    def test_gray_excluded(self):self.assertEqual(f(Image.new('RGB',(10,10),(150,150,150)),(0,0,10,10),8,8)['horizontal_lines'],[])
    def test_sparse_noise(self):
        im=Image.new('RGB',(10,10),'white');im.putpixel((2,2),(0,0,0));self.assertEqual(f(im,(0,0,10,10),8,8)['horizontal_lines'],[])
    def test_bounds(self):
        with self.assertRaises(ValueError):f(Image.new('RGB',(10,10),'white'),(0,0,11,10),8,8)
if __name__=='__main__':unittest.main()
