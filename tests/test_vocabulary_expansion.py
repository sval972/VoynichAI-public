import unittest
from src.statistics.vocabulary_expansion import word_counts,inaccessible,transitions
from src.statistics.separate_passage import make_lexicon
from src.statistics.tied_key_uncertainty import outcomes
class ExpansionTests(unittest.TestCase):
 def test_nested_counts(self):
  a=word_counts([{'target':'ab'},{'target':'ab'}]);b=word_counts([{'target':'ab'},{'target':'ab'},{'target':'ba'}]);self.assertEqual(a,[{'word':'ab','count':2}]);self.assertEqual({r['word'] for r in a}|{r['word'] for r in b},{r['word'] for r in b})
 def test_preserve_inaccessible(self):
  w=word_counts([{'target':'az'},{'target':'ab'}]);self.assertEqual(inaccessible(w,['a','b']),[{'word':'az','count':1}]);self.assertEqual(len(w),2)
 def test_changed_rank(self):
  lex=make_lexicon([{'word':'ab','count':2},{'word':'ba','count':3}]);self.assertEqual(lex['ab'],['ba','ab'])
 def test_new_ambiguity(self):
  a=outcomes('\ue000\ue001',[[0,1]],[0,1],['a','b'],{'ab':['ab']});b=outcomes('\ue000\ue001',[[0,1]],[0,1],['a','b'],{'ab':['ab','ba']});self.assertEqual(a['outputs']['singleton'],'ab');self.assertEqual(b['outputs']['singleton'],'<UNK>')
 def test_transition_conservation(self):
  old=[dict(token_id='1',target='ab',outputs={'primary':'ba'}),dict(token_id='2',target='ab',outputs={'primary':'<UNK>'})];new=[dict(token_id='1',target='ab',outputs={'primary':'ab'}),dict(token_id='2',target='ab',outputs={'primary':'ba'})];r=transitions(old,new,'primary');self.assertEqual(r['wrong']['correct'],1);self.assertEqual(r['abstained']['wrong'],1);self.assertEqual(sum(sum(x.values()) for x in r.values()),2)
