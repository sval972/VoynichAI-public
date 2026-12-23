import unittest
import numpy as np
from src.imaging.local_context_agreement import select_context,assess_context
class LocalContextTests(unittest.TestCase):
    def test_global_grid_complete_roi(self):
        a=np.zeros((96,96),dtype=np.uint8);s=select_context(a,np.ones_like(a,dtype=bool),[17,16,81,80]);self.assertEqual(s['centers'].tolist(),[[48,32],[64,32],[48,48],[64,48],[48,64],[64,64]])
    def test_exact_support_and_boundary(self):
        a=np.arange(32*32,dtype=np.uint8).reshape(32,32);m=np.zeros_like(a,dtype=bool);m[:16]=True;s=select_context(a,m,[0,0,32,32]);self.assertEqual(s['centers'].tolist(),[[16,16]]);np.testing.assert_array_equal(s['reference_samples'][0],a.ravel());m[0,0]=False;self.assertEqual(len(select_context(a,m,[0,0,32,32])['centers']),0)
    def test_empty_and_invalid(self):
        a=np.zeros((64,64),dtype=np.uint8);self.assertEqual(len(select_context(a,np.ones_like(a,dtype=bool),[0,0,31,31])['centers']),0)
        for b in [[-1,0,32,32],[0,0,65,32],[0,0,0,32],[0.,0,32,32]]:
            with self.assertRaises(ValueError):select_context(a,np.ones_like(a,dtype=bool),b)
    def test_accept_refuse_ambiguity_sparse(self):
        s=dict(centers=np.zeros((2,2)));a=dict(patch_scores=np.array([.8,.9]),patch_defined=np.ones(2,dtype=bool));b=dict(patch_scores=np.array([0.,.1]),patch_defined=np.ones(2,dtype=bool));self.assertEqual(assess_context(s,a,b)['status'],'SUPPORTED_LOCAL_IMAGE_AGREEMENT');self.assertEqual(assess_context(s,a,a)['status'],'REFUSE_LOCAL_IMAGE_AGREEMENT');s['centers']=np.zeros((1,2));a={k:v[:1] for k,v in a.items()};self.assertEqual(assess_context(s,a,a)['status'],'UNKNOWN_SPARSE')
if __name__=='__main__':unittest.main()
