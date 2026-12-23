from fractions import Fraction
import unittest,copy
from src.imaging.exact_annotation_rectangle import classify,pixel_membership,number

class Cases(unittest.TestCase):
    def test_orientation(self):
        ring=[[0,0],[2,0],[2,2],[0,2],[0,0]];self.assertEqual(classify(ring,2,2)['status'],'EXACT_SIMPLE_AXIS_ALIGNED_RECTANGLE');self.assertEqual(classify(ring[::-1],2,2)['status'],'EXACT_SIMPLE_AXIS_ALIGNED_RECTANGLE')
    def test_crossing_refused(self):self.assertNotEqual(classify([[0,0],[2,2],[0,2],[2,0],[0,0]],2,2)['status'],'EXACT_SIMPLE_AXIS_ALIGNED_RECTANGLE')
    def test_collinear_extra_not_repaired(self):self.assertEqual(classify([[0,0],[1,0],[2,0],[2,2],[0,2],[0,0]],2,2)['status'],'NOT_EXACT_FOUR_CORNER_RECTANGLE_PATTERN')
    def test_nonfinite(self):
        for v in [True,float('nan'),float('inf')]:
            with self.assertRaises(ValueError):classify([[0,0],[v,0],[2,2],[0,2],[0,0]],2,2)
    def test_rotation_refused(self):
        with self.assertRaises(ValueError):classify([[0,0],[2,0],[2,2],[0,2],[0,0]],2,2,1)
    def test_full(self):self.assertEqual(pixel_membership(['0','0','2','2'],[0,0]),'FULL_PIXEL_CONTAINMENT')
    def test_partial(self):self.assertEqual(pixel_membership(['1/2','0','2','2'],[0,0]),'PARTIAL_PIXEL_INTERSECTION')
    def test_touch_only_outside(self):self.assertEqual(pixel_membership(['0','0','2','2'],[2,0]),'OUTSIDE_NO_POSITIVE_AREA_INTERSECTION')
    def test_float_exactness_not_decimal_repair(self):self.assertEqual(number(.1),Fraction.from_float(.1));self.assertNotEqual(number(.1),Fraction(1,10))
    def test_input_preserved(self):
        ring=[[0,0],[2,0],[2,2],[0,2],[0,0]];before=copy.deepcopy(ring);classify(ring,2,2);self.assertEqual(ring,before)

if __name__=='__main__':unittest.main()
