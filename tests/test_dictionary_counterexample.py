import unittest
from src.statistics.dictionary_counterexample import *
class CounterexampleTests(unittest.TestCase):
 def test_plain(self):self.assertEqual(plain_permutation([2,0,1],[1,0,2]),[0,2,1])
 def test_cycles(self):self.assertEqual(cycles([1,0,2,4,3]),[[0,1],[3,4]])
 def test_path(self):
  p=canonical_path([2,0,1],[1,2,0]);self.assertEqual(p[-1]['key'],[1,2,0]);self.assertEqual(len(p),3)
 def test_identity(self):self.assertEqual(len(canonical_path([1,0],[1,0])),1)
 def test_gain_and_loss(self):
  rows=[dict(token_id='1',target='aa'),dict(token_id='2',target='bb'),dict(token_id='3',target='bb')];d,e=decompose(rows,[0,1],[1,0],['a','b'],{'aa':['aa']});self.assertEqual((d['gains'],d['losses'],d['hit_delta']),(2,1,1));self.assertEqual(d['correct'],0);self.assertEqual(d['true_key_correct'],1)
 def test_unchanged_bag(self):
  d,e=decompose([dict(token_id='1',target='ab')],[0,1],[1,0],['a','b'],{'ab':['ab']});self.assertEqual(d['correct'],1);self.assertEqual(d['counts'],{'both_unchanged':1})
 def test_weighted(self):self.assertEqual(permutation_hits(Counter({'aa':2,'bb':1}),[1,0],['a','b'],{'aa':['aa']}),1)
 def test_bad_permutation(self):
  with self.assertRaises(AssertionError):cycles([0,0])
