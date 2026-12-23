import unittest
from src.statistics.separate_passage import select,make_lexicon,decode,summarize,key_accuracy
class PassageTests(unittest.TestCase):
 def record(self):return [dict(verse_id='x',tokens=[dict(token_id=str(i),eligible=e,outputs={'v':s}) for i,(e,s) in enumerate([(True,'a'),(False,'b'),(True,''),(True,'c'),(True,'d')])])]
 def test_eligibility(self):self.assertEqual([r['token_id'] for r in select(self.record(),'v',1,3)],['3','4'])
 def test_positions(self):self.assertEqual([r['position'] for r in select(self.record(),'v',1,3)],[1,2])
 def test_support(self):
  with self.assertRaises(AssertionError):select(self.record(),'v',0,4)
 def test_ties(self):self.assertEqual(make_lexicon([dict(word='ba',count=2),dict(word='ab',count=2)])['ab'],['ab','ba'])
 def test_frequency(self):self.assertEqual(make_lexicon([dict(word='ba',count=3),dict(word='ab',count=2)])['ab'],['ba','ab'])
 def test_false_hit(self):
  r=decode([dict(token_id='t',book='B',block=0,ciphertext='\ue000\ue001',target='ab')],[0,1],['a','b'],{'ab':['ba']})[0];self.assertTrue(r['bag_hit']);self.assertFalse(r['correct']);self.assertFalse(r['oracle_target_present'])
 def test_coverage(self):
  r=key_accuracy([dict(ciphertext='\ue000\ue000')],[0,2,1],[0,1,2]);self.assertEqual(r['correct_characters'],2);self.assertEqual(r['unobserved_symbols'],[1,2]);self.assertFalse(r['exact_key'])
