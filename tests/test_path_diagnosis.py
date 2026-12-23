import unittest
from src.imaging.path_diagnosis import path_counts,optimal_operation_ranges
class PathDiagnosisTests(unittest.TestCase):
 def test_blank_reset_repeat(self):
  s,p=path_counts([0,1,1,0,1,2,2,0]);self.assertEqual(p,[1,1,2]);self.assertEqual(s['nonblank_frames'],5);self.assertEqual(s['adjacent_repeated_nonblank'],2);self.assertEqual(s['decoded_length'],3)
 def test_empty_path(self):s,p=path_counts([]);self.assertEqual(p,[]);self.assertEqual(s['frames'],0)
 def test_permutation_counts(self):a,_=path_counts([1,1,1,0,0,2]);b,_=path_counts([1,0,1,0,1,2]);self.assertEqual(a['class_counts'],b['class_counts']);self.assertEqual(a['decoded_length'],2);self.assertEqual(b['decoded_length'],4)
 def test_empty_targets(self):r=optimal_operation_ranges([],[]);self.assertEqual(r['edit_distance'],0);self.assertEqual(r['deletions'],[0,0])
 def test_all_delete(self):r=optimal_operation_ranges('abc','');self.assertEqual(r['deletions'],[3,3]);self.assertEqual(r['insertions'],[0,0]);self.assertEqual(r['substitutions'],[0,0])
 def test_all_insert(self):r=optimal_operation_ranges('','ab');self.assertEqual(r['insertions'],[2,2]);self.assertEqual(r['deletions'],[0,0])
 def test_equal(self):r=optimal_operation_ranges('aabb','aabb');self.assertEqual(r['edit_distance'],0)
 def test_ambiguous_operations(self):
  r=optimal_operation_ranges('ab','ba');self.assertEqual(r['edit_distance'],2);self.assertEqual(r['deletions'],[0,1]);self.assertEqual(r['insertions'],[0,1]);self.assertEqual(r['substitutions'],[0,2]);self.assertTrue(r['extrema_are_marginal'])
 def test_length_bound(self):r=optimal_operation_ranges('abc','a');self.assertEqual(r['edit_distance'],2);self.assertEqual(r['length_lower_bound'],2)
if __name__=='__main__':unittest.main()
