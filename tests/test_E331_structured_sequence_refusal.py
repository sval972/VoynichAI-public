import unittest
from fractions import Fraction as F
from itertools import product
from src.statistics.structured_sequence_refusal import mixture_sequence_probability as mixture,structured_family_refusal as refuse

class StructuredRefusalTests(unittest.TestCase):
 def setUp(self):self.rows=((F(3,4),F(1,4)),(F(1,4),F(3,4)))
 def test_empty(self):self.assertEqual(mixture(self.rows,()),1)
 def test_shared_mechanism(self):self.assertEqual(mixture(self.rows,(0,0)),F(5,16));self.assertNotEqual(mixture(self.rows,(0,0)),mixture(self.rows,(0,))**2)
 def test_unequal_multiplicity(self):self.assertEqual(mixture(self.rows,(0,),(3,1)),F(5,8))
 def test_prefix_consistency(self):
  for n in range(4):
   for x in product(range(2),repeat=n):self.assertEqual(sum((mixture(self.rows,x+(i,),(3,1)) for i in range(2)),F()),mixture(self.rows,x,(3,1)))
 def test_full_normalization(self):self.assertEqual(sum((mixture(self.rows,x) for x in product(range(2),repeat=5)),F()),1)
 def test_general_endpoint(self):
  x=refuse(self.rows,self.rows,(0,1),structured_weight=0);self.assertEqual(x['alternative_probability'],x['general_probability'])
 def test_structured_endpoint(self):
  x=refuse(self.rows,self.rows,(0,1));self.assertEqual(x['alternative_probability'],x['structured_probability'])
 def test_hybrid(self):
  x=refuse(self.rows,self.rows,(0,0),structured_weight=F(1,2));self.assertEqual(x['alternative_probability'],(F(5,16)+F(3,8))/2)
 def test_supported_zero_numerator(self):
  x=refuse((self.rows[0],),((F(1),F()),),(1,));self.assertTrue(x['supported']);self.assertEqual(x['e_value'],0);self.assertFalse(x['refuse'])
 def test_null_zero_support(self):
  x=refuse(((F(1),F()),),self.rows,(1,));self.assertFalse(x['supported']);self.assertIsNone(x['e_value']);self.assertTrue(x['refuse'])
 def test_invalid_profiles(self):
  for rows in ((),((.5,.5),),((F(1),F(1)),),((F(-1),F(2)),)):
   with self.assertRaises(ValueError):mixture(rows,())
 def test_invalid_multiplicities(self):
  for m in ((0,1),(True,1),(1,),(.5,1)):
   with self.assertRaises(ValueError):mixture(self.rows,(),m)
 def test_invalid_observations(self):
  for x in ((True,),(-1,),(2,),(0.0,)):
   with self.assertRaises(ValueError):mixture(self.rows,x)
 def test_invalid_weights_thresholds_widths(self):
  for w in (-1,2,.5,True):
   with self.assertRaises(ValueError):refuse(self.rows,self.rows,(),structured_weight=w)
  for t in (0,True,20.0):
   with self.assertRaises(ValueError):refuse(self.rows,self.rows,(),threshold=t)
  with self.assertRaises(ValueError):refuse(self.rows,((F(1),),),())
 def test_supported_underflow(self):
  x=refuse(((F(1,2),F(1,2)),),((F(1,2),F(1,2)),),(0,)*2000);self.assertTrue(x['supported']);self.assertGreater(x['alternative_probability'],0);self.assertEqual(float(x['alternative_probability']),0.0);self.assertEqual(x['e_value'],1)
 def test_no_input_mutation(self):
  rows=[list(x) for x in self.rows];obs=[0,1];mult=[3,1];refuse(rows,rows,obs,multiplicities=mult);self.assertEqual(rows,[list(x) for x in self.rows]);self.assertEqual(obs,[0,1]);self.assertEqual(mult,[3,1])
