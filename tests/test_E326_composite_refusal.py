import unittest
from fractions import Fraction as F
from src.statistics.composite_profile_refusal import dirichlet_sequence_probability as Q,family_refusal
from src.statistics.finite_profile_inference import profile_posterior

class RefusalFixtures(unittest.TestCase):
    def test_empty(self):self.assertEqual(Q([],3),1)
    def test_first_uniform(self):self.assertEqual(Q([2],3),F(1,3))
    def test_binary_repeat(self):self.assertEqual(Q([0,0],2),F(3,8))
    def test_count_order_invariance(self):self.assertEqual(Q([0,1,0,1],2),Q([0,0,1,1],2))
    def test_threshold_equality(self):
        r=family_refusal(((F(1,2),F(1,2)),),[0,0],F(3,2))
        self.assertEqual(r['e_value'],F(3,2));self.assertTrue(r['refuse'])
    def test_zero_support(self):
        r=family_refusal(((F(1),F()),(F(),F(1))),[0,1])
        self.assertIsNone(r['e_value']);self.assertTrue(r['refuse']);self.assertFalse(r['supported'])
    def test_exact_underflow(self):
        p=F(1,10**1000);r=family_refusal(((p,1-p),),[0])
        self.assertEqual(r['e_value'],F(1,2)/p);self.assertTrue(r['supported'])
    def test_duplicate_prior_invariance(self):
        a=(F(3,4),F(1,4));b=(F(1,4),F(3,4))
        x=family_refusal((a,b),[0,0]);y=family_refusal((a,b,b),[0,0])
        self.assertEqual(x['e_value'],y['e_value'])
    def test_concentrated_posterior_can_refuse(self):
        rows=((F(9,10),F(1,10)),(F(4,5),F(1,5)));obs=[1]*20
        self.assertGreater(max(profile_posterior(rows,obs)['class_posterior']),F(99,100))
        self.assertTrue(family_refusal(rows,obs)['refuse'])
    def test_whole_sequence_max(self):
        rows=((F(9,10),F(1,10)),(F(1,10),F(9,10)))
        self.assertEqual(family_refusal(rows,[0,1])['best_family_likelihood'],F(9,100))
    def test_invalid_alpha_width_observation(self):
        for alpha in (0,-1,.5,True):
            with self.assertRaises(ValueError):Q([],2,alpha)
        for width in (0,-1,True,1.5):
            with self.assertRaises(ValueError):Q([],width)
        for obs in ([2],[-1],[True],[.1]):
            with self.assertRaises(ValueError):Q(obs,2)
    def test_invalid_threshold(self):
        for threshold in (0,F(1,2),20.,True):
            with self.assertRaises(ValueError):family_refusal(((F(1),),),[],threshold)

if __name__=='__main__':unittest.main()
