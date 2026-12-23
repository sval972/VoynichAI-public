import unittest
from src.imaging.qualified_lines import eligibility,component_assignment,ctc_minimum_steps
class QualifiedLinesTests(unittest.TestCase):
 def row(self,s):return eligibility([{'content':s}])
 def test_exact_spaces(self):
  s='  אב  גד ';r=self.row(s);self.assertTrue(r['eligible']);self.assertEqual(r['target'],s);self.assertEqual(r['codepoints'],list(map(ord,s)))
 def test_ligature_preserved(self):self.assertTrue(self.row('\ufb4f')['eligible']);self.assertEqual(self.row('\ufb4f')['codepoints'],[0xfb4f])
 def test_delimiters_reject_whole(self):self.assertIn('editorial_delimiter',self.row('אב[גד]')['reasons'])
 def test_latin_not_corrected(self):r=self.row('אבzגד');self.assertFalse(r['eligible']);self.assertEqual(r['target'],'אבzגד');self.assertEqual(r['unknown_codepoints'],['U+007A'])
 def test_vocalization_not_removed(self):self.assertFalse(self.row('א\u05b7')['eligible'])
 def test_no_compatibility_normalization(self):self.assertFalse(self.row('\ufb21')['eligible'])
 def test_empty_and_spaces(self):
  for s in ('','   '):self.assertIn('no_letter_content',self.row(s)['reasons'])
 def test_multiple_or_missing(self):
  for s in ([],[{'content':'א'},{'content':'ב'}]):self.assertFalse(eligibility(s)['eligible'])
 def test_components(self):self.assertEqual(component_assignment([[0,1],[2]],3,[[0,1]]),{0:0,1:0,2:1})
 def test_cross_edges(self):
  with self.assertRaises(ValueError):component_assignment([[0],[1]],2,[[0,1]])
 def test_bad_partitions(self):
  for c in ([[0,0],[1]],[[0],[2]],[[0]]):
   with self.assertRaises(ValueError):component_assignment(c,2,[])
 def test_ctc_repeats(self):self.assertEqual(ctc_minimum_steps([1,1,2,2,2]),8);self.assertEqual(ctc_minimum_steps([]),0)
if __name__=='__main__':unittest.main()
