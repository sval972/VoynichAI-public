import unittest
from src.statistics.optimal_edit_attribution import alignment_attribution
from src.statistics.edit_attribution_summary import summarize_attributions
from tools.E206_context_attribution_helpers import comparisons,ARMS,MODES,SOURCES
class ContextAttributionTests(unittest.TestCase):
 def records(self,bad_source=None):
  out=[]
  for a in ARMS:
   for m in MODES:
    for s in SOURCES:
     target=[2,3];pred=[2,3] if a=='paired_wide' else [2] if a=='paired_near' else [4,4]
     if s==bad_source and a=='paired_wide':pred=[]
     out.append(dict(index=s,arm=a,mode=m,role=s,subset='original',attribution=alignment_attribution(target,pred)))
  return summarize_attributions(out)['groups']
 def test_known_source_directions(self):
  z=comparisons(self.records());self.assertTrue(z['predicates']['deletion_reduction_each_source']);self.assertTrue(z['predicates']['emitted_labels_increase_each_source']);self.assertFalse(z['predicates']['wide_pooled_omission_still_dominant'])
 def test_one_source_failure_not_pooled_away(self):
  z=comparisons(self.records('fit04'));self.assertFalse(z['predicates']['deletion_reduction_each_source']);self.assertFalse(z['predicates']['emitted_labels_increase_each_source'])
 def test_missing_source(self):
  rows=[x for x in self.records() if x['role']!='fit04']
  with self.assertRaises(ValueError):comparisons(rows)
 def test_wrong_arm(self):
  rows=self.records();rows[0]['arm']='chosen'
  with self.assertRaises(ValueError):comparisons(rows)
 def test_exact_rational_deltas(self):
  z=comparisons(self.records());self.assertEqual(z['paired_beam_source_comparisons'][0]['wide_minus_near_operations']['delete'],{'numerator':-1,'denominator':1});self.assertEqual(len(z['pooled_all8configurations']),8)
if __name__=='__main__':unittest.main()
