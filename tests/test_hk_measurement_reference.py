import unittest,math
from fractions import Fraction
from src.statistics.hk_measurement_reference import distributions,bhattacharyya,joint_decomposition
class HKReferenceTest(unittest.TestCase):
 def test_partition(self):self.assertEqual(distributions('abba abca')['pattern'],{'2,2':Fraction(1,2),'2,1,1':Fraction(1,2)})
 def test_leading_empty(self):self.assertEqual(distributions(' ab')['pattern'],{'':Fraction(1,2),'1,1':Fraction(1,2)})
 def test_blank_line(self):self.assertEqual(distributions('\n')['pattern'],{})
 def test_long_exclusion(self):
  r=distributions('a'*51);self.assertEqual(r['pattern'],{});self.assertEqual(r['length'],{'51':1});self.assertEqual(r['unigram'],[1])
 def test_threshold(self):self.assertEqual(distributions('aa aa ab',threshold=2)['pattern'],{'2':1})
 def test_conditional_lowercase(self):
  self.assertEqual(distributions('Aa')['pattern'],{'1,1':1});self.assertEqual(distributions('Aa',remove='[0-9]')['pattern'],{'2':1})
 def test_final_forms(self):self.assertEqual(distributions('\u05db\u05da')['pattern'],{'1,1':1})
 def test_combining_mark(self):self.assertEqual(distributions('\u05d0\u05b0')['length'],{'2':1})
 def test_infinity(self):self.assertTrue(math.isinf(bhattacharyya({'2':1},{'1,1':1})))
 def test_identity(self):self.assertAlmostEqual(bhattacharyya({'a':.5,'b':.5},{'a':.5,'b':.5}),0)
 def test_length_only(self):
  d=joint_decomposition({'2':.8,'4':.2},{'2':.2,'4':.8});self.assertAlmostEqual(d['joint_coefficient'],.8);self.assertAlmostEqual(d['conditional_overlap_loss'],0)
 def test_conditional_only(self):self.assertAlmostEqual(joint_decomposition({'2':.5,'3':.5},{'1,1':.5,'3':.5})['joint_coefficient'],.5)
 def test_both(self):
  d=joint_decomposition({'2':.5,'2,1':.25,'1,1,1':.25},{'1,1':.25,'1,1,1':.75});self.assertAlmostEqual(d['joint_coefficient'],math.sqrt(3)/4);self.assertAlmostEqual(d['joint_coefficient'],d['decomposed_coefficient'])
 def test_invalid_mass(self):
  with self.assertRaises(AssertionError):joint_decomposition({'2':2},{'2':1})
if __name__=='__main__':unittest.main()
