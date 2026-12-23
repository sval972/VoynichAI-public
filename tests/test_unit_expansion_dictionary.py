import unittest,itertools
from src.statistics.unit_expansion_dictionary import infer_dictionary
def oracle(encoded,vocabulary,length=2):
    units=sorted(set(u for row in encoded for u in row));values=[''.join(v) for n in range(1,length+1) for v in itertools.product('ab',repeat=n)];answers=set()
    for assignment in itertools.permutations(values,len(units)):
        key=dict(zip(units,assignment))
        if all(''.join(key[u] for u in row) in vocabulary for row in encoded):answers.add(tuple(sorted(key.items())))
    return answers
class TestDictionary(unittest.TestCase):
 def solve(self,rows,words,**kw):return infer_dictionary(rows,words,max_expansion=2,join_solutions=1000,**kw)
 def test_shared_key(self):
  r=self.solve([[0,1],[1,0]],['ab','ba']);self.assertEqual(r['solutions_found'],2)
 def test_multichar_unique(self):
  r=self.solve([[0,0],[0,1],[1]],['abab','aba','a']);self.assertTrue(r['model_unique_key']);self.assertEqual(r['solutions'],[[[0,'ab'],[1,'a']]])
 def test_injective(self):self.assertEqual(self.solve([[0,1]],['aa'])['solutions_found'],0)
 def test_repeated_unit(self):self.assertEqual(self.solve([[0,0]],['ab'])['solutions_found'],0)
 def test_local_censor_zero(self):
  r=self.solve([[0]],['a'],per_crib_nodes=1);self.assertEqual(r['status'],'CENSORED');self.assertEqual(r['solutions_found'],0)
 def test_joint_censor(self):
  r=self.solve([[0],[1]],['a','b'],join_checks=1);self.assertEqual(r['status'],'CENSORED');self.assertFalse(r['model_unique_key'])
 def test_row_cap(self):self.assertEqual(self.solve([[0]],['a','b'],local_row_cap=1)['status'],'CENSORED')
 def test_total_cap(self):self.assertEqual(self.solve([[0],[1]],['a','b'],total_crib_nodes=1)['status'],'CENSORED')
 def test_literal_order_dedup(self):self.assertEqual(self.solve([[0]],['b','a','a'])['solutions'],self.solve([[0]],['a','b'])['solutions'])
 def test_exhaustive(self):
  for rows,words in [([[0,1],[1,0]],{'ab','ba','aabb','bbaa','abba','baab'}),([[0,0],[0,1],[1,1]],{'aa','bb','aaaa','bbbb','aabb','bbaa'}),([[0,1,2],[2,0]],{'aba','bab','abba','baab','ab','ba','aab','bba'}),([[0],[0,1,0]],{'a','b','aba','bab','aabaa','bbabb'}),([[0,1],[0,1]],{'ab','ba'}),([[0,1,0],[1,0,1]],{'aba','bab','aabaa','bbabb','abba','baab'})]:
   r=self.solve(rows,words);self.assertEqual(r['status'],'COMPLETE');self.assertEqual({tuple(map(tuple,k)) for k in r['solutions']},oracle(rows,words))
 def test_inputs(self):
  for rows,words,kw in [([],['a'],{}),([[True]],['a'],{}),([[0]],[''],{}),([[0]],['a'],{'join_checks':True})]:
   with self.assertRaises(ValueError):self.solve(rows,words,**kw)
