import unittest
from collections import Counter
from src.statistics.redistribution import redistribute,metrics
class RedistributionTests(unittest.TestCase):
 def rows(self):return [dict(token_id=str(i),book='X',block=0,ciphertext=''.join(chr(0xE000+int(c)) for c in w),target='hidden') for i,w in enumerate(['000','111','000','111'])]
 def test_lengths_counts(self):
  r=self.rows();q,order=redistribute(r,82);self.assertEqual([len(x['ciphertext']) for x in q],[3]*4);self.assertEqual(Counter(''.join(x['ciphertext'] for x in r)),Counter(''.join(x['ciphertext'] for x in q)));self.assertEqual(sorted(order),list(range(12)))
 def test_determinism(self):self.assertEqual(redistribute(self.rows(),82),redistribute(self.rows(),82))
 def test_no_target(self):self.assertTrue(all('target' not in r for r in redistribute(self.rows(),82)[0]))
 def test_bags_change(self):
  r=self.rows();q,_=redistribute(r,82);self.assertNotEqual(Counter(''.join(sorted(x['ciphertext'])) for x in r),Counter(''.join(sorted(x['ciphertext'])) for x in q))
 def test_hit_counts(self):
  q=[dict(token_id='1',book='X',block=0,ciphertext='\ue000\ue001'),dict(token_id='2',book='X',block=0,ciphertext='\ue001\ue000'),dict(token_id='3',book='X',block=0,ciphertext='\ue000')];m,p=metrics(q,[0,1],['a','b'],{'ab':['ab','ba']});self.assertEqual((m['occurrence_hits'],m['type_hits'],m['ambiguous_hits'],m['natural_correct']),(2,1,2,None))
 def test_mixed_targets_rejected(self):
  r=self.rows();del r[0]['target']
  with self.assertRaises(AssertionError):metrics(r,[0,1],['a','b'],{})
