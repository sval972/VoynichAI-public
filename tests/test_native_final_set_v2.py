import itertools,random,unittest
from src.statistics.native_final_set_v2 import constraint_graph,solve_graph,capacity
class NativeFinalSetTests(unittest.TestCase):
 def test_repetition_and_conflict(self):
  g=constraint_graph([list('aab'),list('bc'),list('d')]);s=solve_graph(g);self.assertEqual(g['repeated'],[[0,0]]);self.assertEqual(s['alpha'],2);self.assertEqual(s['first_maximum'],[1,3])
 def test_five_positive(self):self.assertEqual(solve_graph(constraint_graph([[str(i)] for i in range(5)]))['five_sets'],[[0,1,2,3,4]])
 def test_empty_rejected(self):
  for x in [[],[[]]]:
   with self.assertRaises(ValueError):constraint_graph(x)
 def test_capacity(self):
  self.assertTrue(capacity(22,0)['missing_allowed_feasible']);self.assertFalse(capacity(23,0)['missing_allowed_feasible']);self.assertTrue(capacity(24,2)['missing_allowed_feasible']);self.assertFalse(capacity(24,2)['observed_five_feasible']);self.assertFalse(capacity(28,10)['missing_allowed_feasible'])
 def test_abstract_injection_exhaustive(self):
  # Small analogue with 2 ordinary and 2 final identities, including absent letters.
  for words in [[[0]],[[0,0]],[[0,1]],[[0,1],[2]],[[0,0],[1,1],[2,2]],[[0],[1],[2],[3]],[[0],[1],[2],[3],[4]]]:
   g=constraint_graph(words);n=len(g['alphabet']);s=solve_graph(g);truth=any(all(sum(p[g['alphabet'].index(x)]>=2 for x in w)<=1 for w in words) for p in itertools.permutations(range(4),n))
   self.assertEqual(capacity(n,s['alpha'],2,2)['missing_allowed_feasible'],truth)
 def test_random_exhaustive(self):
  rng=random.Random(841)
  for k in range(1,9):
   for _ in range(20):
    words=[[i] for i in range(k)]+[[rng.randrange(k) for _ in range(rng.randrange(1,5))] for _ in range(5)];g=constraint_graph(words);s=solve_graph(g);valid=[]
    for size in range(k+1):
     valid.extend(list(c) for c in itertools.combinations(range(k),size) if all(sum(x in c for x in w)<=1 for w in words))
    a=max(map(len,valid));self.assertEqual(s['alpha'],a);self.assertEqual(s['first_maximum'],next(c for c in valid if len(c)==a));self.assertEqual(s['maximum_count'],sum(len(c)==a for c in valid));self.assertEqual(s['five_sets'],[c for c in valid if len(c)==5])
 def test_order_and_relabeling(self):
  w=[list('abc'),list('dad'),list('e')];a=solve_graph(constraint_graph(w));b=solve_graph(constraint_graph([x[::-1] for x in w[::-1]]));self.assertEqual({k:v for k,v in a.items() if not k.endswith('states')},{k:v for k,v in b.items() if not k.endswith('states')})
  mapping=dict(zip('abcde','qpmno'));c=solve_graph(constraint_graph([[mapping[x] for x in word] for word in w]));self.assertEqual(a['alpha'],c['alpha']);self.assertEqual(a['sets_by_size'],c['sets_by_size'])
 def test_cap(self):
  with self.assertRaises(RuntimeError):solve_graph(constraint_graph([[i] for i in range(8)]),10)
if __name__=='__main__':unittest.main()
