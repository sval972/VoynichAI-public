import unittest
from src.statistics.reading_graph import ReadingGraph
class ReadingGraphTests(unittest.TestCase):
 def test_empty(self):
  r=ReadingGraph({'x':['a']}).parse('');self.assertEqual((r['paths'],r['lexical_minimum'],r['readable_nonempty']),(1,'',False))
 def test_unknown(self):
  r=ReadingGraph({'x':['a']}).parse('y');self.assertEqual((r['paths'],r['lexical_minimum'],r['supported']),(0,None,False))
 def test_same_stream_two_paths(self):
  r=ReadingGraph({'x':['a'],'xx':['aa']}).parse('xx');self.assertEqual((r['paths'],r['unique_plaintext'],r['lexical_minimum']),(2,True,'aa'))
 def test_two_streams(self):
  r=ReadingGraph({'x':['a'],'xx':['b']}).parse('xx');self.assertEqual((r['paths'],r['lexical_minimum'],r['lexical_maximum']),(2,'aa','b'))
 def test_same_glyph_multiple_labels(self):self.assertEqual(ReadingGraph({'x':['a','b']}).parse('x')['paths'],2)
 def test_duplicate_labels(self):self.assertEqual(ReadingGraph({'x':['a','a']}).parse('x')['paths'],1)
 def test_component_bounds(self):
  r=ReadingGraph({'x':['a'],'xx':['b']}).parse('xxx');self.assertEqual((r['paths'],r['minimum_components'],r['maximum_components']),(3,2,3))
 def test_length_bounds(self):
  r=ReadingGraph({'x':['abc'],'xx':['d']}).parse('xx');self.assertEqual((r['minimum_plaintext_length'],r['maximum_plaintext_length']),(1,6))
 def test_unicode_literal(self):
  g=ReadingGraph({'é':['ע']});self.assertEqual(g.parse('é')['lexical_minimum'],'ע');self.assertEqual(g.parse('e\u0301')['paths'],0)
 def test_empty_book(self):
  with self.assertRaises(ValueError):ReadingGraph({})
 def test_empty_key(self):
  with self.assertRaises(ValueError):ReadingGraph({'':['a']})
 def test_empty_label(self):
  with self.assertRaises(ValueError):ReadingGraph({'x':['']})
 def test_string_collection(self):
  with self.assertRaises(ValueError):ReadingGraph({'x':'abc'})
 def test_bad_query(self):
  with self.assertRaises(ValueError):ReadingGraph({'x':['a']}).parse(1)
 def test_edge_order(self):self.assertEqual(ReadingGraph({'xx':['b'],'x':['a']}).parse('xx')['edges'],ReadingGraph({'x':['a'],'xx':['b']}).parse('xx')['edges'])
 def test_dead_edges(self):
  r=ReadingGraph({'x':['a'],'z':['b']}).parse('xzq');self.assertTrue(all(not x['active'] for x in r['edges']));self.assertEqual(r['paths'],0)
 def test_large_exact_integer(self):
  r=ReadingGraph({'x':['a'],'xx':['b']}).parse('x'*100);a,b=1,1
  for _ in range(100):a,b=b,a+b
  self.assertEqual(r['paths'],a);self.assertGreater(r['paths'],2**64)
 def test_prefix_lexical_bounds(self):
  r=ReadingGraph({'x':['a','aa'],'y':['b']}).parse('xy');self.assertEqual((r['lexical_minimum'],r['lexical_maximum']),('aab','ab'))
if __name__=='__main__':unittest.main()
