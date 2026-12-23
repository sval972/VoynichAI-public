import unittest
from src.imaging.archetype_positive_box import candidate_pixel_box

class Tests(unittest.TestCase):
    def test_integer_flip(self):self.assertEqual(candidate_pixel_box([1,2,4,6],10,10)['containing_pixel_box'],[1,4,4,8])
    def test_fractional(self):self.assertEqual(candidate_pixel_box([1.25,2.25,4.75,6.75],10,10)['containing_pixel_box'],[1,3,5,8])
    def test_full_image(self):self.assertEqual(candidate_pixel_box([0,0,3,4],3,4)['containing_pixel_box'],[0,0,3,4])
    def test_nonzero_rotation(self):
        for angle in [1,-1,float('nan'),True]:
            with self.assertRaises(ValueError):candidate_pixel_box([0,0,1,1],2,2,angle)
    def test_negative_or_outside(self):
        for box in [[-1,0,1,1],[0,-1,1,1],[0,0,3,1],[0,0,1,3]]:
            with self.assertRaises(ValueError):candidate_pixel_box(box,2,2)
    def test_bad_types(self):
        for box,w,h in [([True,0,1,1],2,2),([0,0,1,float('inf')],2,2),([0,0,1,1],2.0,2)]:
            with self.assertRaises(ValueError):candidate_pixel_box(box,w,h)
    def test_zero_area(self):
        with self.assertRaises(ValueError):candidate_pixel_box([1,1,1,2],3,3)
    def test_no_clipping(self):
        self.assertEqual(candidate_pixel_box([.001,.001,.999,.999],1,1)['containing_pixel_box'],[0,0,1,1])
        with self.assertRaises(ValueError):candidate_pixel_box([0,0,1.00001,1],1,1)

if __name__=='__main__':unittest.main()
