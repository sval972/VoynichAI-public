import unittest,itertools
from src.statistics.partial_dictionary_relaxation import DictionaryRelaxation
class TestRelaxation(unittest.TestCase):
 def test_fixed_match(self):self.assertEqual(DictionaryRelaxation(['ab']).check([0,1],{0:'a',1:'b'})['classification'],'POSSIBLE_RELAXED')
 def test_fixed_miss(self):self.assertEqual(DictionaryRelaxation(['ba']).check([0,1],{0:'a',1:'b'})['classification'],'IMPOSSIBLE_RELAXED_COMPLETE')
 def test_nonempty(self):self.assertEqual(DictionaryRelaxation(['a']).check([0,1],{0:'a'})['classification'],'IMPOSSIBLE_RELAXED_COMPLETE')
 def test_bound(self):self.assertEqual(DictionaryRelaxation(['abbb'],max_expansion=2).check([0,1],{0:'a'})['classification'],'IMPOSSIBLE_RELAXED_COMPLETE')
 def test_unknown_repeat_relaxed(self):self.assertEqual(DictionaryRelaxation(['ab'],max_expansion=1).check([0,0],{})['classification'],'POSSIBLE_RELAXED')
 def test_unknown_injective_relaxed(self):self.assertEqual(DictionaryRelaxation(['aa'],max_expansion=1).check([0,1],{})['classification'],'POSSIBLE_RELAXED')
 def test_unused_fixed_collision_relaxed(self):self.assertEqual(DictionaryRelaxation(['ab'],max_expansion=1).check([0,1],{0:'a',2:'b'})['classification'],'POSSIBLE_RELAXED')
 def test_known_repeat(self):self.assertEqual(DictionaryRelaxation(['ab']).check([0,0],{0:'a'})['classification'],'IMPOSSIBLE_RELAXED_COMPLETE')
 def test_literal_unicode(self):self.assertEqual(DictionaryRelaxation(['किं']).check([0,1],{0:'क'})['classification'],'POSSIBLE_RELAXED')
 def test_cache_equivalence(self):
  a=DictionaryRelaxation(['ab','aab','baba'],2,0);b=DictionaryRelaxation(['ab','aab','baba'],2,1)
  for row,key in [([0,1],{0:'a'}),([0,1,0],{0:'a'}),([1,0],{0:'a'}),([0,1],{0:'a'})]:self.assertEqual(a.check(row,key),b.check(row,key))
 def test_sound_exhaustive(self):
  values=['a','b','aa','ab','ba','bb'];vocab=['ab','ba','aab','bba','aba','bab','abba'];gate=DictionaryRelaxation(vocab,2)
  for row in [[0,1],[0,0],[0,1,2],[2,1,0],[0,1,0]]:
   units=sorted(set(row))
   for assignment in itertools.permutations(values,len(units)):
    key=dict(zip(units,assignment));word=''.join(key[u] for u in row)
    if word not in vocab:continue
    for mask in range(1<<len(units)):
     partial={u:key[u] for j,u in enumerate(units) if mask&(1<<j)};self.assertEqual(gate.check(row,partial)['classification'],'POSSIBLE_RELAXED')
 def test_invalid(self):
  with self.assertRaises(ValueError):DictionaryRelaxation(['ab']).check([0],{0:'a',1:'a'})
