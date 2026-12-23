import unittest,math
import numpy as np
from src.imaging.image_patch_agreement import bilinear,correlations,select_patches,patch_points,assess
class PatchAgreementTests(unittest.TestCase):
    def test_bilinear_known_values(self):
        a=np.array([[0,10],[20,30]],dtype=np.uint8);v,ok=bilinear(a,[[.5,.5],[1,1],[-.01,0]])
        np.testing.assert_array_equal(v,[15,30,0]);self.assertEqual(ok.tolist(),[True,True,False])
    def test_exhaustive_binary_bilinear(self):
        points=[(x/2,y/2) for y in range(5) for x in range(5)]
        for mask in range(512):
            a=np.array([(mask>>i)&1 for i in range(9)],dtype=np.uint8).reshape(3,3);v,ok=bilinear(a,points)
            for actual,(x,y) in zip(v,points):
                x0,y0=math.floor(x),math.floor(y);dx,dy=x-x0,y-y0;x1,y1=min(x0+1,2),min(y0+1,2);expected=(1-dx)*(1-dy)*int(a[y0,x0])+dx*(1-dy)*int(a[y0,x1])+(1-dx)*dy*int(a[y1,x0])+dx*dy*int(a[y1,x1]);self.assertEqual(actual,expected)
            self.assertTrue(ok.all())
    def test_photometry_and_constant(self):
        a=np.array([[1,2,3],[1,1,1]],dtype=float);b=np.array([[12,14,16],[4,4,4]],dtype=float);m=np.ones_like(a,dtype=bool)
        r,ok=correlations(a,b,m,m);self.assertAlmostEqual(r[0],1);self.assertFalse(ok[1]);self.assertEqual(r[1],-1)
    def test_opposite_and_invalid(self):
        a=np.array([[1,2,3]],dtype=float);m=np.ones_like(a,dtype=bool);r,ok=correlations(a,-a,m,m);self.assertTrue(ok[0]);self.assertEqual(r[0],-1)
        bad=m.copy();bad[0,1]=False;r,ok=correlations(a,a,m,bad);self.assertFalse(ok[0])
    def test_patch_partition(self):
        a=np.zeros((256,256),dtype=np.uint8);s=select_patches(a,np.ones_like(a,dtype=bool));self.assertEqual(len(s['centers']),72);self.assertEqual(len(set(s['cellids'])),8)
        for center,points,cell in zip(s['centers'],patch_points(s['centers']),s['cellids']):
            self.assertTrue(all(int(x)//64+4*(int(y)//64)==cell for x,y in points));self.assertEqual((int(cell)%4+int(cell)//4)%2,1)
    def test_repeating_ambiguity_refused(self):
        s=select_patches(np.zeros((256,256),dtype=np.uint8),np.ones((256,256),dtype=bool));good=dict(cells={str(c):1. for c in set(s['cellids'])},median_cell_score=1.,defined_fraction=1.)
        self.assertEqual(assess(s,good,good)['status'],'REFUSE_PIXEL_AGREEMENT')
    def test_empty_support(self):self.assertEqual(len(select_patches(np.zeros((64,64),dtype=np.uint8),np.zeros((64,64),dtype=bool))['centers']),0)
    def test_bad_inputs(self):
        with self.assertRaises(ValueError):bilinear(np.zeros((2,2),dtype=np.uint8),[[float('nan'),0]])
        with self.assertRaises(ValueError):select_patches(np.zeros((2,2),dtype=float),np.ones((2,2),dtype=bool))
if __name__=='__main__':unittest.main()
