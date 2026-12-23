import unittest
from collections import Counter
from src.statistics.type_weighting import scores,select_candidate
class TypeTests(unittest.TestCase):
 def test_repeat_invariant(self):
  a=scores(Counter({'aa':1}),[0,1],['a','b'],{'aa'});b=scores(Counter({'aa':7}),[0,1],['a','b'],{'aa'});self.assertEqual(a['type_hits'],b['type_hits']);self.assertEqual(b['occurrence_hits'],7)
 def test_anagram_collapse(self):
  bags=Counter(''.join(sorted(w)) for w in ['ab','ba']);self.assertEqual(scores(bags,[0,1],['a','b'],{'ab'})['types'],1)
 def test_disagreement(self):
  a=['a','b'];d={'aa','ab'};bags=Counter({'aa':1,'bb':10,'ab':1});x=scores(bags,[0,1],a,d);y=scores(bags,[1,0],a,d);self.assertEqual(x['type_hits'],y['type_hits']);self.assertLess(x['occurrence_hits'],y['occurrence_hits'])
 def test_bijection(self):self.assertEqual(scores(Counter({'aa':1,'ab':2,'bb':3}),[1,0],['a','b'],{'aa','ab','bb'})['type_hits'],3)
 def test_selection(self):
  rr=[dict(stage='estimation',budget=b,start=s,scores={'type_hits':h}) for b,s,h in [(5000,2,3),(50000,0,3),(5000,0,2)]];self.assertEqual(select_candidate(rr)['start'],2)
 def test_no_truth_selection(self):
  rr=[dict(stage='estimation',budget=None,start=None,scores={'type_hits':100}),dict(stage='estimation',budget=5000,start=0,scores={'type_hits':1})];self.assertEqual(select_candidate(rr)['budget'],5000)
