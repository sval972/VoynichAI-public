import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.analyze_fixed_terminal_outputs import rows_for,aggregate
class Tests(unittest.TestCase):
 def test_boundary(self):
  r=rows_for('am ar om',19);self.assertEqual([x['position'] for x in r],['nonlast','nonlast','last']);self.assertEqual(aggregate(r,'A')['delta'],'1/2')
 def test_filter_no_reassignment(self):
  r=rows_for('ar am r',19);a=aggregate(r,'B');self.assertEqual(a['positions']['last']['words'],0);self.assertEqual(a['positions']['nonlast']['words'],2);self.assertIsNone(a['delta'])
 def test_short_lines(self):
  r=rows_for('m\nar am\nar ar am',19);self.assertEqual(aggregate(r,'A')['eligible_lines'],1);self.assertEqual(aggregate(r,'C')['eligible_lines'],3);self.assertEqual(aggregate(r,'A')['excluded_words'],3)
 def test_no_pair(self):
  a=aggregate(rows_for('ol dy in',19),'A');self.assertIsNone(a['delta']);self.assertEqual(a['prediction'],'unassessable');self.assertEqual(a['positions']['last']['endings'],{'n':1})
 def test_negative_and_zero(self):
  self.assertEqual(aggregate(rows_for('am am ar',19),'A')['prediction'],'failed');self.assertEqual(aggregate(rows_for('ar ar ar',19),'A')['delta'],'0')
 def test_refuse_normalization(self):
  for s in ['AR am ar','ar  am ar','ar.am ar ar','ar am ar\n\n']:
   with self.assertRaises(AssertionError):rows_for(s,19)
if __name__=='__main__':unittest.main()
