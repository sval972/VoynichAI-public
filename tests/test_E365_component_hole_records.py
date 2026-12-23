import unittest,copy
from tools.E365_component_hole_records import isolate,source_holes
def ring():return dict(area=8,bbox=[2,2,5,5],pixels=[y*7+x for y in range(2,5) for x in range(2,5) if (x,y)!=(3,3)])
class Adapter(unittest.TestCase):
    def test_bbox(self):
        m,w,h=isolate(ring(),7,7);self.assertEqual((w,h),(3,3));self.assertEqual(list(m),[1,1,1,1,0,1,1,1,1])
    def test_global_membership(self):self.assertEqual(source_holes(ring(),7,7,8),[dict(area=1,bbox=[3,3,4,4],pixels=[24])])
    def test_tiny_hole_retained(self):self.assertEqual(source_holes(ring(),7,7,4)[0]['area'],1)
    def test_empty_refused(self):
        with self.assertRaises(ValueError):isolate(dict(area=0,bbox=[0,0,0,0],pixels=[]),7,7)
    def test_invalid_geometry(self):
        bad=ring();bad['bbox']=[1,2,5,5]
        with self.assertRaises(ValueError):isolate(bad,7,7)
    def test_nonmutation(self):
        v=ring();old=copy.deepcopy(v);source_holes(v,7,7,8);self.assertEqual(v,old)
