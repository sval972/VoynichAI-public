import unittest
import numpy as np
from src.imaging.local_frame_support import original_points,compose_inverse,local_support
I=[[1,0,0],[0,1,0]]
def case(target=None,source=None,center=(50,50),radius=250):
    a=np.array([[40,40],[60,40],[40,60],[60,60]]*2,dtype=float) if source is None else np.asarray(source,dtype=float);b=a if target is None else np.asarray(target,dtype=float);return local_support(a,b,np.arange(len(a)),I,[100,100],[100,100],[100,100],[100,100],center,radius)
class Cases(unittest.TestCase):
    def test_pixel_centers(self):self.assertTrue(np.array_equal(original_points([[0,0],[1,1]],[200,400],[100,100]),[[.5,1.5],[2.5,5.5]]))
    def test_identity_support(self):r=case();self.assertEqual(r['status'],'PASS_LOCAL_CONTEXT_LOCATION_SUPPORT');self.assertEqual(r['quadrants'],4)
    def test_radius_inclusive(self):r=case(source=[[55,50],[56,50]],radius=5);self.assertEqual([x['match_index'] for x in r['selected_check_rows']],[0])
    def test_outlier_not_dropped(self):
        target=np.array([[40,40],[60,40],[40,60],[60,60]]*25+[[45,45]],float);source=target.copy();source[-1]+=[10,0];r=case(target,source);self.assertEqual(r['p95_primary_pixels'],0);self.assertEqual(r['max_primary_pixels'],10);self.assertEqual(r['check_pairs'],101);self.assertEqual(r['status'],'REFUSE_LOCAL_CONTEXT_LOCATION_SUPPORT')
    def test_sparse_refuses(self):self.assertFalse(case(source=[[40,40]])['gates']['at_least8_check_pairs'])
    def test_one_quadrant_refuses(self):self.assertFalse(case(source=[[40,40]]*8)['gates']['at_least3_quadrants'])
    def test_composition(self):
        a=[[0,-2,100],[2,0,10]];b=[[1,0,4],[0,1,5]];c=compose_inverse(a,b);point=np.array([7,9,1]);self.assertTrue(np.allclose(np.asarray(a)@np.r_[c@point,1],np.asarray(b)@point))
    def test_duplicate_checks_refuse(self):
        with self.assertRaises(ValueError):local_support([[0,0]],[[0,0]],np.array([0,0]),I,[1,1],[1,1],[1,1],[1,1],[0,0])
if __name__=='__main__':unittest.main()
