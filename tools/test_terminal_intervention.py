import sys,unittest
from pathlib import Path
from fractions import Fraction
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.run_terminal_intervention import patch,OLD,NEW
from tools.analyze_terminal_intervention import supply,reduction
from tools.analyze_fixed_terminal_outputs import rows_for,aggregate
class Tests(unittest.TestCase):
 def test_edit_scope(self):
  raw=('head\n'+OLD+'\ntail\n').encode()
  for v in NEW:
   got=patch(raw,v);self.assertEqual(got.decode().replace(NEW[v],OLD).encode(),raw)
 def test_baseline_identity(self):self.assertEqual(patch(OLD.encode(),'BASE'),OLD.encode())
 def test_specific_mapping_scope(self):
  s=NEW['BLOCK_LR'];self.assertEqual(s.count('lastToken.equals('),4)
  for t in ['ol','or','al','ar']:self.assertIn('"'+t+'"',s)
  for t in ['iin','iiin','in','am','om','im']:self.assertNotIn('"'+t+'"',s)
 def test_zero_m(self):
  r=rows_for('ar ar ar',19);self.assertEqual(supply(r),0);self.assertEqual(aggregate(r,'A')['delta'],'0');self.assertEqual(reduction(Fraction(1,10),supply(r)),1)
 def test_no_pair(self):self.assertIsNone(aggregate(rows_for('ol dy in',19),'A')['delta'])
 def test_exact_reduction(self):self.assertEqual(reduction(Fraction(1,10),Fraction(1,40)),Fraction(3,4));self.assertIsNone(reduction(Fraction(0),Fraction(0)))
 def test_negative_reduction(self):self.assertEqual(reduction(Fraction(1,10),Fraction(1,5)),-1)
if __name__=='__main__':unittest.main()
