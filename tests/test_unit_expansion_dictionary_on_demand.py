import unittest,itertools
from src.statistics.unit_expansion_dictionary_on_demand import infer_on_demand
from tests.test_unit_expansion_dictionary import oracle
class TestOnDemand(unittest.TestCase):
 def solve(self,rows,words,**kw):return infer_on_demand(rows,words,max_expansion=2,max_solutions=1000,**kw)
 def test_complete_oracle(self):
  for rows,words in [([[0,1],[1,0]],{'ab','ba','aabb','bbaa','abba','baab'}),([[0,0],[0,1],[1,1]],{'aa','bb','aaaa','bbbb','aabb','bbaa'}),([[0,1,2],[2,0]],{'aba','bab','abba','baab','ab','ba','aab','bba'}),([[0],[0,1,0]],{'a','b','aba','bab','aabaa','bbabb'}),([[0,1],[0,1]],{'ab','ba'}),([[0,1,0],[1,0,1]],{'aba','bab','aabaa','bbabb','abba','baab'})]:
   r=self.solve(rows,words);self.assertEqual(r['status'],'COMPLETE');self.assertEqual({tuple(map(tuple,k)) for k in r['solutions']},oracle(rows,words))
 def test_compound_unique(self):self.assertEqual(self.solve([[0,0],[0,1],[1]],['abab','aba','a'])['solutions'],[[[0,'ab'],[1,'a']]])
 def test_nodes_censored(self):self.assertEqual(self.solve([[0]],['a'],max_nodes=1)['status'],'CENSORED')
 def test_checks_censored(self):self.assertEqual(self.solve([[0]],['a','b'],max_word_checks=1)['status'],'CENSORED')
 def test_solutions_censored(self):self.assertFalse(infer_on_demand([[0]],['a'],max_solutions=1)['model_unique_key'])
 def test_duplicate(self):self.assertEqual(self.solve([[0,1],[0,1]],['ab','ab'])['solutions'],[[[0,'a'],[1,'b']]])
 def test_injective(self):self.assertEqual(self.solve([[0,1]],['aa'])['solutions'],[])
 def test_repeat(self):self.assertEqual(self.solve([[0,0]],['ab'])['solutions'],[])
 def test_empty_vocabulary(self):self.assertEqual(self.solve([[0]],[])['status'],'COMPLETE')
 def test_input(self):
  with self.assertRaises(ValueError):self.solve([[0]],['a'],max_nodes=True)
 def test_literal_dedup(self):self.assertEqual(self.solve([[0]],['b','a','a']),self.solve([[0]],['a','b']))
