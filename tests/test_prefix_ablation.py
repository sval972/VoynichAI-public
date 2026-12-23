import unittest
from src.statistics.prefix_ablation import parse,surface_table
from tests.test_prefix_lineage import fixture
class AblationTests(unittest.TestCase):
 def test_base_preserved(self):self.assertEqual(parse(fixture())[2]['special_proposals'],1)
 def test_ordinary_q_remains(self):
  text=fixture().replace('2\t40','2\t73').replace('73\ttrue','73\tfalse');s=parse(text,True)[2];self.assertEqual(s['special_proposals'],0);self.assertEqual(s['trigger_prefixes'],{'q':1});self.assertEqual(s['trigger_opportunities'],1)
 def test_actual_special_rejected(self):
  with self.assertRaises(AssertionError):parse(fixture(),True)
 def test_surface_no_cross_line(self):self.assertEqual(surface_table(['dy','q'])['boundaries'],0)
 def test_surface_table(self):self.assertEqual(surface_table(['dy q a q','x a'])['cells'],[[2,1],[0,1]])
 def test_empty_condition(self):self.assertIsNone(surface_table(['a q'])['p_q_given_dy'])
 def test_one_bit_mi(self):self.assertAlmostEqual(surface_table(['dy q','a b'])['mi_bits'],1)
 def test_zero_mi(self):self.assertAlmostEqual(surface_table(['dy q','dy b','a q','a b'])['mi_bits'],0)
