import unittest
from PIL import Image
from src.imaging.approved_page_extraction import extract_page,source_rectangle
class ApprovedPageExtractionTests(unittest.TestCase):
    def image(self):
        im=Image.new('RGB',(5,4));im.putdata([(x,y,x+y) for y in range(4) for x in range(5)]);return im
    def test_all_150_rectangles(self):
        im=self.image();count=0
        for left in range(5):
            for right in range(left+1,6):
                for top in range(4):
                    for bottom in range(top+1,5):
                        a=extract_page(im,[left,top,right,bottom]);expected=[(x,y,x+y) for y in range(top,bottom) for x in range(left,right)]
                        self.assertEqual(list(a.getdata()),expected);self.assertEqual(source_rectangle([0,0,a.width,a.height],[left,top,right,bottom]),[left,top,right,bottom]);count+=1
        self.assertEqual(count,150)
    def test_source_not_mutated(self):
        im=self.image();before=im.tobytes();out=extract_page(im,[1,1,3,3]);out.putpixel((0,0),(255,255,255));self.assertEqual(im.tobytes(),before)
    def test_bad_bounds(self):
        for e in ([-1,0,1,1],[0,0,6,4],[2,0,1,1],[0,0,1,0]):
            with self.assertRaises(ValueError):extract_page(self.image(),e)
    def test_no_silent_float_or_bool(self):
        for e in ([0.,0,1,1],[False,0,1,1],[0,0,1]):
            with self.assertRaises(ValueError):extract_page(self.image(),e)
    def test_no_mode_conversion(self):
        with self.assertRaises(ValueError):extract_page(Image.new('L',(5,4)),[0,0,1,1])
    def test_view_rectangle_bounds(self):
        with self.assertRaises(ValueError):source_rectangle([0,0,6,4],[0,0,5,4])
if __name__=='__main__':unittest.main()
