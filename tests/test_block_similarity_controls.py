import unittest
import numpy as np
from src.statistics.block_similarity_controls import counts,weights,reduced_coordinates,cosine_matrix
class BlockSimilarityTests(unittest.TestCase):
    def setUp(self):self.docs=[list('aaaabbc')]*4+[list('dddeef')]*4;self.v=list('abcdef');self.x=counts(self.docs,self.v)
    def test_literal_counts(self):np.testing.assert_array_equal(self.x[0],[4,2,1,0,0,0]);np.testing.assert_array_equal(self.x[4],[0,0,0,3,2,1])
    def test_order_invariance(self):np.testing.assert_array_equal(self.x,counts([list(reversed(d)) for d in self.docs],self.v))
    def test_unknown(self):
        with self.assertRaises(ValueError):counts([['z']],self.v)
    def test_duplicate(self):
        with self.assertRaises(ValueError):counts(self.docs,list('aabc'))
    def test_tfidf(self):np.testing.assert_allclose(weights(self.x,'TFIDF'),self.x*np.log(2),rtol=1e-14)
    def test_entropy(self):np.testing.assert_allclose(weights(self.x,'LE'),np.log1p(self.x)/3,atol=1e-14)
    def test_unused_columns(self):self.assertTrue(np.all(np.isfinite(weights(np.c_[self.x,np.zeros(8)],'TFIDF'))))
    def test_negative(self):
        with self.assertRaises(ValueError):weights([[-1]],'TF')
    def test_method(self):
        with self.assertRaises(ValueError):weights(self.x,'unknown')
    def test_rank_refusal(self):
        for k in (0,7,True,1.5):
            with self.assertRaises(ValueError):reduced_coordinates(self.x,k)
    def test_rank_two_cosines(self):
        for m in ('TF','TFIDF','LE'):
            z,_=reduced_coordinates(weights(self.x,m),2);c=cosine_matrix(z)
            for i in range(8):
                for j in range(8):self.assertAlmostEqual(c[i][j],float((i<4)==(j<4)),places=12)
    def test_rank_one_refuses_discarded_group(self):
        z,_=reduced_coordinates(self.x,1);c=cosine_matrix(z);self.assertIsNone(c[4][4]);self.assertIsNone(c[0][4]);self.assertAlmostEqual(c[0][1],1)
    def test_renaming(self):
        a=cosine_matrix(reduced_coordinates(self.x,2)[0]);b=cosine_matrix(reduced_coordinates(self.x[:,::-1],2)[0]);np.testing.assert_allclose(a,b,atol=1e-12)
    def test_zero_refusal(self):self.assertEqual(cosine_matrix([[0,0],[1,0]]),[[None,None],[None,1.]])
    def test_copy(self):z=weights(self.x,'TF');z[0,0]=99;self.assertEqual(self.x[0,0],4)
if __name__=='__main__':unittest.main()
