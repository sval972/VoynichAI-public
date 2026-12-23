import unittest,itertools
from src.statistics.exact_order import inspect_word,analyze_graph,check_training_record

def feasible(words):
 vertices=set(u for w in words for u in w);edges={(e['a'],e['b']) for w in words for e in inspect_word(w)['edges']};return analyze_graph(vertices,edges)
def brute(words):
 for order in itertools.permutations(sorted(set(u for w in words for u in w))):
  rank={u:i for i,u in enumerate(order)}
  if all(all(rank[a]<=rank[b] for a,b in zip(w,w[1:])) for w in words):return True
 return False
class ExactOrderTests(unittest.TestCase):
 def test_sorted(self):self.assertTrue(feasible(['aaabbc','ab','bc','c'])['feasible'])
 def test_contiguous(self):self.assertFalse(inspect_word('aaaa')['impossible'])
 def test_alternation(self):self.assertEqual(inspect_word('aabab')['aba'],[0,2,3])
 def test_conflicting_words(self):
  self.assertFalse(feasible(['ab','ba'])['feasible']);self.assertFalse(inspect_word('ab')['impossible'])
 def test_cross_three(self):self.assertEqual(feasible(['ab','bc','ca'])['cycles'],[['a','b','c','a']])
 def test_isolated(self):self.assertEqual(feasible(['aa','b'])['topological_order'],['a','b'])
 def test_multichar(self):self.assertFalse(feasible([['letter one','unit-2','letter one']])['feasible'])
 def test_bijection(self):
  words=['aaabcc','bd','dd'];mapping=dict(zip('abcd',['x','q','z','a']));self.assertEqual(feasible(words)['feasible'],feasible([[mapping[u] for u in w] for w in words])['feasible'])
 def test_reverse(self):
  for words in [['ab','ba'],['ab','bc'],['abba']]:self.assertEqual(feasible(words)['feasible'],feasible([w[::-1] for w in words])['feasible'])
 def test_empty(self):
  with self.assertRaises(ValueError):inspect_word([])
  with self.assertRaises(ValueError):analyze_graph([],[])
 def test_self_edge(self):
  with self.assertRaises(ValueError):analyze_graph(['a'],[('a','a')])
 def test_exhaustive_words(self):
  for n in range(1,6):
   for w in itertools.product('abc',repeat=n):self.assertEqual(not inspect_word(w)['impossible'],brute([w]));self.assertEqual(feasible([w])['feasible'],brute([w]))
 def test_exhaustive_two_words(self):
  words=[w for n in [1,2,3] for w in itertools.product('abc',repeat=n)]
  for a in words:
   for b in words:self.assertEqual(feasible([a,b])['feasible'],brute([a,b]))
 def test_training_guard(self):
  split={'f1':dict(split='train',pages=['f1r'])};r=dict(split='train',folio_group='f1',page='f1r');check_training_record(r,split)
  for patch in [dict(split='test'),dict(page='f2r')]:
   with self.assertRaises(ValueError):check_training_record(dict(r,**patch),split)
  with self.assertRaises(ValueError):check_training_record(r,{'f1':dict(split='validation',pages=['f1r'])})
if __name__=='__main__':unittest.main()
