import unittest,copy
from tools.E396_bounded_layered_rendering import decode
from tools.E397_independent_graph_audit import audit
class AuditTests(unittest.TestCase):
    def test_valid_missing_pixel(self):
        pts=[(0,0),(1,0)];key={'a':[(0,0),(1,0),(1,1)]};d=decode(pts,key,[0],1);v=audit(d,pts,key,[0],1,10000);self.assertEqual(v['renderings'],1)
    def test_source_mask_corruption_rejected(self):
        pts=[(0,0),(1,0)];key={'a':pts};d=decode(pts,key,[0],0);d['candidates'][0]['bits_hex']='0x1'
        with self.assertRaises(AssertionError):audit(d,pts,key,[0],0,10000)
    def test_false_route_count_rejected(self):
        pts=[(0,0),(1,0)];key={'a':pts};d=decode(pts,key,[0],0);d['exact_rendering_count']=2
        with self.assertRaises(AssertionError):audit(d,pts,key,[0],0,10000)
if __name__=='__main__':unittest.main()
