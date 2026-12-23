import unittest
from fractions import Fraction
from src.statistics.optimal_edit_attribution import alignment_attribution
from src.statistics.edit_attribution_summary import summarize_attributions
class Fixtures(unittest.TestCase):
 def rec(self,a,b,arm='paired_pixel',mode='beam32'):return dict(index='fixture',arm=arm,mode=mode,role='fit01',subset='original92',attribution=alignment_attribution(a,b))
 def value(self,r):return Fraction(r['numerator'],r['denominator'])
 def test_match(self):s=summarize_attributions([self.rec([2,3],[2,3])]);self.assertEqual(s['groups'][0]['reference_labels'],2);self.assertEqual(self.value(s['groups'][0]['operation_expectations']['match']),2)
 def test_delete_class(self):s=summarize_attributions([self.rec([2]*3,[2]*2)]);c=next(z for z in s['classes'] if z['class_id']==2);self.assertEqual(c['reference_support'],3);self.assertEqual(self.value(c['delete']),1)
 def test_insert_class(self):s=summarize_attributions([self.rec([2]*2,[2]*3)]);c=next(z for z in s['classes'] if z['class_id']==2);self.assertEqual(c['predicted_support'],3);self.assertEqual(self.value(c['insert']),1)
 def test_substitution_pairs(self):s=summarize_attributions([self.rec([2,3],[3,2])]);self.assertEqual(len(s['substitution_pairs']),2);self.assertTrue(all(self.value(z['expected_substitutions'])==Fraction(1,3) for z in s['substitution_pairs']))
 def test_zero_support_retained(self):s=summarize_attributions([self.rec([],[])]);self.assertEqual(len(s['classes']),32);self.assertTrue(all(z['reference_support']==0 and z['predicted_support']==0 for z in s['classes']))
 def test_mode_groups_separate(self):s=summarize_attributions([self.rec([2],[2]),self.rec([2],[3],mode='greedy')]);self.assertEqual(len(s['groups']),2);self.assertEqual(len(s['classes']),64)
if __name__=='__main__':unittest.main()
