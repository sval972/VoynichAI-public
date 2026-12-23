import unittest
from fractions import Fraction as F
from itertools import product
from math import prod
from src.statistics.grouped_exact_sequence_probability import GroupedExactProfiles as Model,fraction_receipt
class GroupedSequenceTests(unittest.TestCase):
 def setUp(self):self.rows=((F(3,4),F(1,4)),(F(1,3),F(2,3)),(F(1),F()))
 def test_empty(self):r=Model(self.rows).evaluate(());self.assertEqual(r['sequence_probability'],1);self.assertEqual(r['maximum_profile_probability'],1)
 def test_unequal_weights(self):self.assertEqual(Model(self.rows,(3,2,1)).evaluate((0,))['sequence_probability'],F(47,72))
 def test_exhaustive_products(self):
  m=Model(self.rows,(3,2,1))
  for n in range(5):
   for obs in product(range(2),repeat=n):
    LL=[prod((row[i] for i in obs),start=F(1)) for row in self.rows];r=m.evaluate(obs);self.assertEqual(r['sequence_probability'],sum((w*p for w,p in zip((3,2,1),LL)),F())/6);self.assertEqual(r['maximum_profile_probability'],max(LL))
 def test_shared_not_resampled(self):m=Model(self.rows);self.assertNotEqual(m.evaluate((0,0))['sequence_probability'],m.evaluate((0,))['sequence_probability']**2)
 def test_prefix_consistency(self):
  m=Model(self.rows,(3,2,1))
  for obs in product(range(2),repeat=3):self.assertEqual(sum((m.evaluate(obs+(i,))['sequence_probability'] for i in range(2)),F()),m.evaluate(obs)['sequence_probability'])
 def test_full_normalization(self):m=Model(self.rows);self.assertEqual(sum((m.evaluate(x)['sequence_probability'] for x in product(range(2),repeat=4)),F()),1)
 def test_all_zero_likelihood(self):r=Model(((F(1),F()),)).evaluate((1,));self.assertEqual(r['sequence_probability'],0);self.assertEqual(r['maximum_profile_probability'],0)
 def test_common_denominator_collapsing(self):m=Model(((F(1,4),F(3,4)),(F(3,4),F(1,4))));self.assertEqual(len(m.groups),1)
 def test_distinct_denominators(self):self.assertEqual(len(Model(self.rows).groups),3)
 def test_count_probability_not_multinomial(self):self.assertEqual(Model(((F(1,2),F(1,2)),)).evaluate((0,1))['sequence_probability'],F(1,4))
 def test_exact_underflow(self):r=Model(((F(1,2),F(1,2)),)).evaluate((0,)*2000);self.assertGreater(r['sequence_probability'],0);self.assertEqual(float(r['sequence_probability']),0.0)
 def test_invalid_weights(self):
  for w in ((0,1,1),(True,1,1),(1,),(.5,1,1)):
   with self.assertRaises(ValueError):Model(self.rows,w)
 def test_invalid_profiles(self):
  for p in ((),((.5,.5),),((F(1),F(1)),),((F(-1),F(2)),)):
   with self.assertRaises(ValueError):Model(p)
 def test_invalid_observations(self):
  for obs in ((-1,),(2,),(True,),(0.0,)):
   with self.assertRaises(ValueError):Model(self.rows).evaluate(obs)
 def test_input_retention(self):rows=[list(x) for x in self.rows];obs=[0,1];m=Model(rows,[3,2,1]);m.evaluate(obs);self.assertEqual(rows,[list(x) for x in self.rows]);self.assertEqual(obs,[0,1])
 def test_receipt_normalized(self):self.assertEqual(fraction_receipt(F(2,4)),fraction_receipt(F(1,2)))
 def test_receipt_distinct(self):self.assertNotEqual(fraction_receipt(F(1,2))['sha256'],fraction_receipt(F(2,3))['sha256'])
 def test_receipt_zero(self):self.assertIsNone(fraction_receipt(F())['display_log2_probability'])
 def test_receipt_underflow(self):self.assertEqual(fraction_receipt(F(1,2**2000))['display_log2_probability'],-2000)
 def test_receipt_invalid(self):
  for p in (-1,True,.5):
   with self.assertRaises(ValueError):fraction_receipt(p)
