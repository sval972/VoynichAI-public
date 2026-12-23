import unittest,itertools,random
from src.statistics.native_final_set import constraint_graph
from src.statistics.final_support_bound import bounds,final_audit
class FinalSupportTests(unittest.TestCase):
 def test_weight_not_cardinality(self):
  g=constraint_graph([list('a')]*20+[list('bc')]);r=bounds(g,ordinary=3,finals=2);self.assertEqual(r['mechanisms']['MISSING_ALLOWED']['maximum_support'],21);self.assertEqual(r['mechanisms']['MISSING_ALLOWED']['maximum_sets'],[[0,1],[0,2]])
 def test_repeat_exclusion(self):
  r=bounds(constraint_graph([list('aa'),list('b')]),ordinary=2,finals=1);self.assertEqual(r['mechanisms']['MISSING_ALLOWED']['maximum_sets'],[[1]])
 def test_capacity(self):
  r=bounds(constraint_graph([list('abcd')]),ordinary=1,finals=2);self.assertFalse(r['inventory_feasible']);self.assertIsNone(r['mechanisms']['MISSING_ALLOWED']['maximum_support'])
 def test_empty_and_five(self):
  r=bounds(dict(alphabet=[],frequency=[],repeated=[],edges=[],eligible=[]));self.assertEqual(r['mechanisms']['MISSING_ALLOWED']['maximum_support'],0);self.assertFalse(r['mechanisms']['OBSERVED_FIVE']['feasible'])
 def test_permutation(self):
  words=[list('abc'),list('bd'),list('ee'),list('af')];self.assertEqual(bounds(constraint_graph(words)),bounds(constraint_graph([w[::-1] for w in words])))
 def test_audit(self):
  rr=final_audit([dict(target='מלך',token_id='1'),dict(target='ךם',token_id='2'),dict(target='אב',token_id='3')]);self.assertTrue(rr[0]['contains_final']);self.assertFalse(rr[0]['nonterminal_final']);self.assertTrue(rr[1]['multiple_finals']);self.assertTrue(rr[1]['nonterminal_final']);self.assertFalse(rr[2]['contains_final'])
 def test_exhaustive(self):
  rng=random.Random(94)
  for _ in range(50):
   words=[[rng.choice('abcde') for _ in range(rng.randrange(1,5))] for _ in range(8)];g=constraint_graph(words);r=bounds(g,ordinary=3,finals=2)
   if not r['inventory_feasible']:continue
   for mode in ['MISSING_ALLOWED','OBSERVED_FIVE']:
    possible=[]
    for k in range(3):
     for subset in itertools.combinations(g['alphabet'],k):
      if k<max(0,len(g['alphabet'])-3) or (mode=='OBSERVED_FIVE' and k!=2):continue
      counts=[sum(c in subset for c in w) for w in words]
      if max(counts,default=0)<=1:possible.append(sum(counts))
    self.assertEqual(r['mechanisms'][mode]['maximum_support'],max(possible,default=None))
 def test_old_builder_empty_contract(self):
  with self.assertRaises(ValueError):constraint_graph([])
 def test_cap(self):
  with self.assertRaises(RuntimeError):bounds(constraint_graph([list('a'),list('b')]),cap=1)
if __name__=='__main__':unittest.main()
