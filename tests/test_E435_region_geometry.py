import unittest,json
from fractions import Fraction as F
from tools.E435_region_geometry import envelope,crop_plan
class Fixtures(unittest.TestCase):
    def test_decimal(self):r=json.loads('{"id":1,"points":[[40.1,50.2],[60.3,80.4]]}',parse_float=F);self.assertEqual(crop_plan(r,(200,200))['clipped_integer_box'],[1,11,100,120])
    def test_ring(self):self.assertEqual(envelope(dict(shape='ring',cx=100,cy=100,rxOuter=20,ryOuter=30)),(80,70,120,130))
    def test_clipping_preserved(self):z=crop_plan(dict(id=1,points=[[0,0],[20,20]]),(100,100));self.assertTrue(z['clipping_applied']);self.assertEqual(z['unclipped_integer_box'],[-39,-39,59,59])
    def test_outside_flag(self):self.assertFalse(crop_plan(dict(id=1,points=[[-1,0],[20,20]]),(100,100))['source_envelope_contained'])
    def test_float_refused(self):
        with self.assertRaises(ValueError):envelope(dict(points=[[.1,0],[1,1]]))
    def test_bad_shapes(self):
        for r in [dict(points=[]),dict(points=[[1,1]]),dict(points=[[1,2,3],[4,5]]),dict(shape='ring',cx=1,cy=1,rxOuter=0,ryOuter=1)]:
            with self.assertRaises(ValueError):envelope(r)
if __name__=='__main__':unittest.main()
