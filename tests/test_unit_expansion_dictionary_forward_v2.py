import unittest
from src.statistics.unit_expansion_dictionary_forward import infer_forward
from tests.test_unit_expansion_dictionary import oracle
class TestForward(unittest.TestCase):
 def solve(self,row,words,**kw):return infer_forward(row,words,max_expansion=2,max_solutions=1000,**kw)
 def test_complete_oracle(self):
  for rows,words in [([[0,1],[1,0]],{'ab','ba','aabb','bbaa','abba','baab'}),([[0,0],[0,1],[1,1]],{'aa','bb','aaaa','bbbb','aabb','bbaa'}),([[0,1,2],[2,0]],{'aba','bab','abba','baab','ab','ba','aab','bba'}),([[0],[0,1,0]],{'a','b','aba','bab','aabaa','bbabb'}),([[0,1],[0,1]],{'ab','ba'}),([[0,1,0],[1,0,1]],{'aba','bab','aabaa','bbabb','abba','baab'})]:
   r=self.solve(rows,words);self.assertEqual(r['status'],'COMPLETE');self.assertEqual({tuple(map(tuple,k)) for k in r['solutions']},oracle(rows,words))
 def test_compound(self):self.assertEqual(self.solve([[0,0],[0,1],[1]],['abab','aba','a'])['solutions'],[[[0,'ab'],[1,'a']]])
 def test_initial_contradiction(self):
  r=self.solve([[0,1,2]],['ab']);self.assertEqual(r['status'],'COMPLETE');self.assertEqual(r['solutions'],[]);self.assertFalse(r['initial_relaxation_possible'])
 def test_gate_cap(self):self.assertEqual(self.solve([[0],[1]],['a','b'],max_gate_calls=1)['status'],'CENSORED')
 def test_node_cap(self):self.assertEqual(self.solve([[0]],['a'],max_nodes=1)['status'],'CENSORED')
 def test_word_cap(self):self.assertEqual(self.solve([[0]],['a','b'],max_word_checks=1)['status'],'CENSORED')
 def test_solution_cap(self):self.assertFalse(infer_forward([[0]],['a'],max_solutions=1)['model_unique_key'])
 def test_cache_eviction(self):
  rows=[[0,1],[1,0]];v=['ab','ba','aabb','bbaa'];a=self.solve(rows,v,gate_cache_entries=0);b=self.solve(rows,v,gate_cache_entries=1);self.assertEqual(a['solutions'],b['solutions']);self.assertEqual(a['status'],b['status'])
 def test_deep_duplicates(self):
  r=self.solve([[0]]*1200,['ab']);self.assertEqual(r['status'],'COMPLETE');self.assertEqual(r['solutions'],[[[0,'ab']]]);self.assertEqual(r['forward_unique_constraints'],1);self.assertEqual(r['main_word_occurrences'],1200)
 def test_literal_unicode(self):
  r=self.solve([[0,1]],['किं']);self.assertEqual(r['status'],'COMPLETE');self.assertEqual(r['solutions_found'],2)
 def test_invalid(self):
  with self.assertRaises(ValueError):self.solve([[0]],['a'],max_gate_calls=True)
 def test_injective_repeat(self):self.assertEqual(self.solve([[0,0],[0,1]],['ab','aa'])['solutions'],[[[0,'a'],[1,'b']]])
 def test_injective_refusal(self):self.assertEqual(self.solve([[0,1]],['aa'])['solutions'],[])
