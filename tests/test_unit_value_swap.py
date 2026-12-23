import unittest
from src.statistics.unit_value_swap import evaluate
class TestSwap(unittest.TestCase):
 def test_ambiguous(self):
  r=evaluate([[0,1],[1,0]],{0:'a',1:'b'},['ab','ba'],0,1);self.assertEqual(r['classification'],'ADMISSIBLE_VALUE_SWAP');self.assertEqual(r['changed_word_indices'],[0,1])
 def test_refusal(self):self.assertEqual(evaluate([[0,1]],{0:'a',1:'b'},['ab'],0,1)['first_negative_index'],0)
 def test_unaffected(self):self.assertEqual(evaluate([[2],[0]],{0:'a',1:'b',2:'c'},['a','b','c'],0,1)['affected_word_indices'],[1])
 def test_repeat(self):self.assertEqual(evaluate([[0,0]],{0:'a',1:'b'},['aa'],0,1)['negative_reading'],'bb')
 def test_literal_multichar(self):self.assertEqual(evaluate([[0],[1]],{0:'ab',1:'a'},['ab','a'],0,1)['classification'],'ADMISSIBLE_VALUE_SWAP')
 def test_invalid(self):
  with self.assertRaises(ValueError):evaluate([[0]],{0:'a'},['a'],0,0)
