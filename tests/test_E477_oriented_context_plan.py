import unittest
from tools.E477_oriented_context_plan import plans

def vector(i=0,a=None,e=None,gid=1):
    return dict(source_ordinal=i,token_index=i,gallow_id=gid,a=a or [30,40],e=e or [50,40])

class PlanTests(unittest.TestCase):
    def test_known_rectangle(self):
        p=plans([vector()],{1:[[35,30],[45,30]]},[80,80],2)
        self.assertEqual(p['shared_normal_bounds'],[-12,2])
        self.assertEqual(p['plans'][0]['origin'],[28.,28.])
        self.assertEqual(p['plans'][0]['size'],[24,14])
        self.assertTrue(p['plans'][0]['contained'])
    def test_shared_height_not_per_label(self):
        p=plans([vector(),vector(1,gid=2)],{1:[[35,30]],2:[[35,20]]},[80,80],2)
        self.assertEqual(p['shared_normal_bounds'],[-22,2])
        self.assertEqual(p['plans'][0]['size'][1],p['plans'][1]['size'][1])
    def test_degenerate_refused(self):
        with self.assertRaises(ValueError):plans([vector(e=[30,40])],{},[80,80],2)
    def test_outside_flag_not_clipped(self):
        p=plans([vector(a=[1,1],e=[10,1])],{},[80,80],2)['plans'][0]
        self.assertFalse(p['contained']);self.assertEqual(p['origin'],[-1.,-1.])

if __name__=='__main__':unittest.main()
