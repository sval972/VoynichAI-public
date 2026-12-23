import unittest
from src.statistics.tied_key_uncertainty import outcomes,summarize,UNK
class UncertaintyTests(unittest.TestCase):
 def test_agree_but_ambiguous(self):
  r=outcomes('\ue000\ue001',[[0,1],[1,0]],[0,1],['a','b'],{'ab':['ab','ba']});self.assertEqual(r['outputs']['consensus'],'ab');self.assertEqual(r['outputs']['singleton'],UNK)
 def test_key_disagreement(self):
  r=outcomes('\ue000',[[0,1],[1,0]],[0,1],['a','b'],{'a':['a'],'b':['b']});self.assertEqual(r['outputs']['consensus'],UNK)
 def test_partial_coverage(self):
  r=outcomes('\ue000',[[0,1],[1,0]],[0,1],['a','b'],{'a':['a']});self.assertEqual(r['outputs']['singleton'],UNK)
 def test_unique_wrong_possible(self):
  r=outcomes('\ue000\ue001',[[0,1]],[0,1],['a','b'],{'ab':['ba']});r['target']='ab';s=summarize([r],'singleton',{'ba'});self.assertEqual(s['wrong'],1);self.assertEqual(s['errors']['target_outside_vocabulary'],1)
 def test_unknown(self):
  r=outcomes('\ue000',[[0,1]],[0,1],['a','b'],{});self.assertTrue(all(v==UNK for v in r['outputs'].values()))
