import unittest
from decimal import Decimal as D
from tools.E463_orientation_hints import extract,angle,delta,exact
class OrientationTests(unittest.TestCase):
    def record(self):return dict(id=1,inclination=D('90'),ringCenter={'cx':D('1.5'),'cy':2},wordVec=[0,0,0,4],x1=0,y1=0,x2=0,y2=4,token='WITHHELD_TOKEN',attribute=['WITHHELD_CLASS'])
    def test_exact_and_quarter_turn(self):
        r=extract(self.record());self.assertEqual(r['angles_degrees']['XYpairs'],90);self.assertEqual(r['convention_residuals_degrees']['XYpairs_degrees'],0);self.assertEqual(r['ring_center_fraction'],['3/2','2'])
    def test_wrap(self):self.assertEqual(delta(179,-179),2);self.assertEqual(delta(-180,180),0)
    def test_degenerate_explicit(self):self.assertIsNone(angle([[0,0],[0,0]]))
    def test_semantic_fields_omitted(self):
        r=extract(self.record());self.assertNotIn('token',r);self.assertNotIn('attribute',r);self.assertNotIn('WITHHELD',str(r))
    def test_invalid_numeric(self):
        for value in [True,1.,'1',D('NaN'),D('Infinity')]:
            with self.assertRaises(ValueError):exact(value)
    def test_bad_vector_or_id(self):
        for key,value in [('wordVec',[0,1]),('id',True),('ringCenter',None)]:
            r=self.record();r[key]=value
            with self.assertRaises(ValueError):extract(r)
if __name__=='__main__':unittest.main()
