import unittest
from tools.E471_segment_display import segment
class SegmentDisplayTests(unittest.TestCase):
    def test_exact_quantization(self):self.assertEqual(segment([['1/2','1/2'],[2,3]],[0,0,4,4],3),[(2,2),(6,9)])
    def test_outside_refused(self):
        with self.assertRaises(ValueError):segment([[-1,0],[2,2]],[0,0,4,4],3)
    def test_float_bool_and_bad_scale(self):
        for points,scale in [([[True,0],[1,1]],3),([[.5,0],[1,1]],3),([[0,0],[1,1]],True)]:
            with self.assertRaises(ValueError):segment(points,[0,0,4,4],scale)
if __name__=='__main__':unittest.main()
