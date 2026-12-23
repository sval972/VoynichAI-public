import unittest
from fractions import Fraction as F
from src.statistics.finite_profile_inference import profile_posterior,joint_prediction,validate_profiles

class ExactProfiles(unittest.TestCase):
    rows=((F(3,4),F(1,4)),(F(1,4),F(3,4)))
    def test_unequal_multiplicity(self):
        r=profile_posterior(self.rows,[0],[1,2])
        self.assertEqual(r['class_posterior'],(F(3,5),F(2,5)))
        self.assertEqual(r['single_description_posterior'],(F(3,5),F(1,5)))
        self.assertEqual(r['marginal_probability'],F(5,12))
    def test_joint_differs_product_marginals(self):
        post=(F(1,2),F(1,2))
        self.assertEqual(joint_prediction(self.rows,[0,0],post),F(5,16))
        self.assertNotEqual(joint_prediction(self.rows,[0,0],post),F(1,4))
    def test_order_invariance(self):
        self.assertEqual(profile_posterior(self.rows,[0,1,0]),profile_posterior(self.rows,[1,0,0]))
    def test_empty_data_retains_prior(self):
        self.assertEqual(profile_posterior(self.rows,[],[1,2])['class_posterior'],(F(1,3),F(2,3)))
    def test_unsupported(self):
        self.assertFalse(profile_posterior(((F(1),F()),),[1])['supported'])
    def test_exact_underflow(self):
        p=F(1,10**1000)
        self.assertTrue(profile_posterior(((p,1-p),),[0])['supported'])
    def test_zero_to_zero_counts(self):
        self.assertEqual(profile_posterior(((F(1),F()),),[0])['class_posterior'],(F(1),))
    def test_invalid_profiles(self):
        for rows in ((),((.5,.5),),((F(2),F(-1)),),((F(1),),(F(1),F()))):
            with self.assertRaises(ValueError): validate_profiles(rows)
    def test_invalid_observations(self):
        for obs in ([True],[-1],[2],[.5]):
            with self.assertRaises(ValueError): profile_posterior(self.rows,obs)
    def test_invalid_multiplicity(self):
        for m in ([1],[0,1],[True,1],[1,F(1)]):
            with self.assertRaises(ValueError): profile_posterior(self.rows,[],m)
    def test_invalid_posterior(self):
        for p in ((F(1),),(F(-1),F(2)),(.5,.5),(F(1),F(1))):
            with self.assertRaises(ValueError): joint_prediction(self.rows,[0],p)
    def test_exact_alias_cap(self):
        r=profile_posterior(self.rows,[0]*100,[24,24])
        self.assertLessEqual(max(r['single_description_posterior']),F(1,24))

if __name__=='__main__': unittest.main()
