import unittest
from fractions import Fraction as F
from src.imaging.annotation_frame_map import selected_transform,forward,inverse,map_polygon,exact_number
HEADER='paragraph,origin_x,origin_y,scale,offset_dx,offset_dy,role\n'
class FrameTests(unittest.TestCase):
    def test_decimal_and_scientific(self):
        t=selected_transform(HEADER+'1,1.25,-2.5,2e0,0.1,-0.2,?\n',1)
        self.assertEqual(forward([3,4],t),(F(57,20),F(-7,10)))
    def test_offset_after_scaling(self):
        t=selected_transform(HEADER+'1,100,200,10,7,11,?\n',1)
        self.assertEqual(forward([30,40],t),(F(110),F(215)))
    def test_inverse_roundtrip_grid(self):
        t=selected_transform(HEADER+'1,-2.125,8.75,3.14159,-0.005,0.0001,?\n',1)
        for x in range(-8,9):
            for y in range(-7,8):self.assertEqual(inverse(forward([F(x,7),F(y,11)],t),t),(F(x,7),F(y,11)))
    def test_reject_float_bool_nonfinite(self):
        for v in [1.5,True,None,'NaN','Infinity','1/0']:
            with self.assertRaises(ValueError):exact_number(v)
    def test_reject_duplicate_absent_and_noninteger_id(self):
        for raw,idx in [(HEADER+'1,0,0,1,0,0,?\n'*2,1),(HEADER+'P1,0,0,1,0,0,?\n',1),(HEADER+'1,0,0,1,0,0,?\n',True)]:
            with self.assertRaises(ValueError):selected_transform(raw,idx)
    def test_reject_bad_csv_and_scale(self):
        for raw in [HEADER+'1,0,0,0,0,0,?\n',HEADER+'1,0,0,-1,0,0,?\n',HEADER+'1,0,0,1,0\n',HEADER+'1,0,0,1,0,0,?,extra\n','id,x,y\n1,2,3\n']:
            with self.assertRaises(ValueError):selected_transform(raw,1)
    def test_polygon_envelope_axis_order(self):
        t=selected_transform(HEADER+'1,10,20,2,1,-1,?\n',1)
        p,b=map_polygon([[0,0],[4,0],[1,6]],t)
        self.assertEqual(p,[(F(11),F(19)),(F(13),F(19)),(F(23,2),F(22))]);self.assertEqual(b,(F(11),F(19),F(13),F(22)))
    def test_degenerate_and_bad_points(self):
        t=selected_transform(HEADER+'1,0,0,1,0,0,?\n',1)
        for pts in [[],[[0,0],[1,1]],[[0,0],[0,1],[0,2]],[[0,0],[1,1],[2,True]],[[0,0],[1,1],[2,3,4]]]:
            with self.assertRaises(ValueError):map_polygon(pts,t)
if __name__=='__main__':unittest.main()
