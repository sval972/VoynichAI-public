import unittest
from src.statistics.unit_word_incidence import components,replacement_domain
class TestIncidence(unittest.TestCase):
 def test_connected(self):self.assertEqual(components([[0,1],[1,2]])[0]['unit_ids'],[0,1,2])
 def test_singletons(self):self.assertTrue(components([[0],[0],[1,2]])[0]['one_unit_only_component'])
 def test_repeated_not_single_word(self):self.assertFalse(components([[0,0]])[0]['one_unit_only_component'])
 def test_source_order_multiplicity(self):
  r=components([[2],[0,1],[2],[1,1]])[0];self.assertEqual(r['source_word_indices'],[1,3]);self.assertEqual(r['unit_occurrences'],4)
 def test_replacements(self):self.assertEqual(replacement_domain(0,{0:'a',1:'b'},['a','b','ab','ba'],2),['a','ab','ba'])
 def test_invalid(self):
  with self.assertRaises(ValueError):components([[True]])
