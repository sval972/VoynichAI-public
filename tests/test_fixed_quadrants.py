import unittest
from PIL import Image
from src.imaging.fixed_quadrants import quadrant_boxes

class TestFixedQuadrants(unittest.TestCase):
    def test_minimum(self):self.assertEqual(quadrant_boxes(2,2)[0][1],(0,0,1,1))
    def test_even(self):self.assertEqual(quadrant_boxes(8,6)[3][1],(4,3,8,6))
    def test_odd(self):self.assertEqual(quadrant_boxes(7,9)[3][1],(3,4,7,9))
    def test_zero(self):
        with self.assertRaises(ValueError):quadrant_boxes(0,2)
    def test_too_narrow(self):
        with self.assertRaises(ValueError):quadrant_boxes(1,2)
    def test_noninteger(self):
        with self.assertRaises(ValueError):quadrant_boxes(2.5,4)
    def test_no_gaps_or_overlap(self):
        for w,h in [(2,2),(3,2),(5,7),(8,6)]:
            hits={}
            for _,(a,b,c,d) in quadrant_boxes(w,h):
                for x in range(a,c):
                    for y in range(b,d):hits[x,y]=hits.get((x,y),0)+1
            self.assertEqual(len(hits),w*h);self.assertEqual(set(hits.values()),{1})
    def test_source_pixel_identity(self):
        im=Image.new('RGB',(5,7));im.putdata([(n,n*2,n*3) for n in range(35)])
        assembled=Image.new(im.mode,im.size)
        for _,box in quadrant_boxes(*im.size):assembled.paste(im.crop(box),box[:2])
        self.assertEqual(assembled.tobytes(),im.tobytes())

if __name__=='__main__':unittest.main()
