import unittest,math
from fractions import Fraction
from src.statistics.optimal_edit_attribution import alignment_attribution
class Fixtures(unittest.TestCase):
 def value(self,r,k):z=r['operation_expectations'][k];return Fraction(z['numerator'],z['denominator'])
 def test_empty(self):r=alignment_attribution([],[]);self.assertEqual(r['optimal_alignment_paths'],1);self.assertEqual(r['events'],[])
 def test_identical(self):r=alignment_attribution([2,3],[2,3]);self.assertEqual(r['edit_distance'],0);self.assertEqual(self.value(r,'match'),2)
 def test_substitution(self):r=alignment_attribution([2],[3]);self.assertEqual(self.value(r,'substitute'),1)
 def test_delete(self):self.assertEqual(self.value(alignment_attribution([2],[]),'delete'),1)
 def test_insert(self):self.assertEqual(self.value(alignment_attribution([],[2]),'insert'),1)
 def test_repeat_two(self):r=alignment_attribution([2,2],[2]);self.assertEqual(r['optimal_alignment_paths'],2);self.assertEqual(self.value(r,'delete'),1);self.assertEqual([Fraction(x['path_numerator'],x['path_denominator']) for x in r['events']],[Fraction(1,2)]*4)
 def test_repeat_three(self):r=alignment_attribution([2]*3,[2]*2);self.assertEqual(r['optimal_alignment_paths'],3)
 def test_transposed(self):r=alignment_attribution([2,3],[3,2]);self.assertEqual(r['optimal_alignment_paths'],3);self.assertTrue(all(self.value(r,k)==Fraction(2,3) for k in r['operation_expectations']))
 def test_long_combinatorial(self):r=alignment_attribution([2]*40,[2]*20);self.assertEqual(r['optimal_alignment_paths'],math.comb(40,20));self.assertEqual(r['edit_distance'],20)
 def test_boundaries(self):r=alignment_attribution([2,3],[3]);self.assertEqual([x['reference_index'] for x in r['events'] if x['operation']=='delete'],[0])
 def test_unicode_ids_literal(self):r=alignment_attribution([0x5da],[0x5db]);self.assertEqual(r['edit_distance'],1)
 def test_no_zero_events(self):self.assertTrue(all(x['path_numerator']>0 for x in alignment_attribution([2,3,2],[3,2,3])['events']))
if __name__=='__main__':unittest.main()
