import unittest
from fractions import Fraction as F
from src.statistics.context_reading_graph import ContextReadingGraph,uniform_weights
class ContextGraphTests(unittest.TestCase):
 def model(self,book,start=None,transition=None):
  a,b=uniform_weights(book);return ContextReadingGraph(book,start or a,transition or b)
 def test_empty(self):
  r=self.model({'x':['a']}).parse([]);self.assertEqual((r['paths'],r['total_weight'],r['selected_plaintext']),(1,F(1),''))
 def test_unknown(self):
  r=self.model({'x':['a']}).parse(['z']);self.assertEqual((r['paths'],r['total_weight'],r['selected_plaintext']),(0,F(0),None))
 def test_same_stream_paths(self):
  r=self.model({'x':['a'],'xx':['aa']}).parse(['xx']);self.assertEqual((r['paths'],r['best_paths'],r['selected_stream_weight']),(2,2,F(2)));self.assertTrue(r['unique_best_plaintext'])
 def test_multiple_best_streams(self):
  r=self.model({'x':['a'],'xx':['b']}).parse(['xx']);self.assertFalse(r['unique_best_plaintext']);self.assertEqual((r['best_plaintext_minimum'],r['best_plaintext_maximum']),('aa','b'))
 def test_maximum_path_not_stream_mode(self):
  r=self.model({'x':['a'],'xx':['aa','b']},{'a':F(1),'b':F(3,2)}).parse(['xx']);self.assertEqual(r['selected_plaintext'],'b');self.assertEqual(r['selected_stream_conditional_mass'],F(3,7))
 def test_start_only_once(self):
  r=self.model({'x':['a']},{'a':F(2)},{('a','a'):F(3)}).parse(['x','x']);self.assertEqual(r['total_weight'],F(6))
 def test_internal_label_transitions(self):
  r=self.model({'x':['ab']},{'a':F(2),'b':F(5)},{('a','a'):F(1),('a','b'):F(3),('b','a'):F(7),('b','b'):F(1)}).parse(['x','x']);self.assertEqual(r['total_weight'],F(126))
 def test_separator_blocks_cipher_matching(self):
  m=self.model({'xx':['a']});self.assertEqual(m.parse(['x','x'])['paths'],0);self.assertEqual(m.parse(['xx'])['paths'],1)
 def test_prefix_lexical_order(self):
  r=self.model({'x':['a','aa'],'y':['b']}).parse(['xy']);self.assertEqual((r['best_plaintext_minimum'],r['best_plaintext_maximum']),('aab','ab'))
 def test_unicode_literal(self):
  m=self.model({'é':['ע']});self.assertEqual(m.parse(['é'])['selected_plaintext'],'ע');self.assertEqual(m.parse(['e\u0301'])['paths'],0)
 def test_rational_exact(self):
  r=self.model({'x':['a']},{'a':F(1,3)},{('a','a'):F(2,7)}).parse(['xxx']);self.assertEqual(r['total_weight'],F(4,147))
 def test_duplicate_labels_deduplicated(self):self.assertEqual(self.model({'x':['a','a']}).parse(['x'])['paths'],1)
 def test_weight_float_rejected(self):
  with self.assertRaises(ValueError):self.model({'x':['a']},{'a':1.0})
 def test_weight_zero_rejected(self):
  with self.assertRaises(ValueError):self.model({'x':['a']},{'a':F(0)})
 def test_weight_negative_rejected(self):
  with self.assertRaises(ValueError):self.model({'x':['a']},{'a':F(-1)})
 def test_weight_bool_rejected(self):
  with self.assertRaises(ValueError):self.model({'x':['a']},{'a':True})
 def test_missing_start(self):
  with self.assertRaises(ValueError):ContextReadingGraph({'x':['a','b']},{'a':1},{(a,b):1 for a in 'ab' for b in 'ab'})
 def test_missing_transition(self):
  with self.assertRaises(ValueError):ContextReadingGraph({'x':['a']},{'a':1},{})
 def test_extra_transition(self):
  with self.assertRaises(ValueError):ContextReadingGraph({'x':['a']},{'a':1},{('a','a'):1,('a','b'):1})
 def test_empty_token_rejected(self):
  with self.assertRaises(ValueError):self.model({'x':['a']}).parse([''])
 def test_nonstring_token_rejected(self):
  with self.assertRaises(ValueError):self.model({'x':['a']}).parse([3])
 def test_bad_token_container(self):
  with self.assertRaises(ValueError):self.model({'x':['a']}).parse('x')
 def test_multiple_labels(self):self.assertEqual(self.model({'x':['a','b']}).parse(['x'])['paths'],2)
 def test_unknown_after_known(self):self.assertEqual(self.model({'x':['a']}).parse(['x','z'])['paths'],0)
 def test_uniform_matches_structural_counts(self):
  from src.statistics.reading_graph import ReadingGraph
  b={'x':['a'],'xx':['b']};r=self.model(b).parse(['x'*25]);self.assertEqual(r['total_weight'],ReadingGraph(b).parse('x'*25)['paths'])
 def test_known_selected_mass_aggregated(self):
  r=self.model({'x':['a'],'xx':['aa','b']}).parse(['xx']);self.assertEqual(r['selected_stream_conditional_mass'],F(2,3))
if __name__=='__main__':unittest.main()
