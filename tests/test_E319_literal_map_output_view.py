import unittest
from src.statistics.literal_map_output_view import LiteralMapOutputView as View

class Tests(unittest.TestCase):
 def test_identity(self):
  v=View('ab',{'a':'a','b':'b'});self.assertEqual(v.canonicalize('abxy'),'abxy')
 def test_swap(self):
  v=View('ab',{'a':'b','b':'a'});self.assertEqual(v.canonicalize('abba'),'baab')
 def test_disjoint_unicode(self):
  v=View('ab',{'a':'α','b':'ב'});self.assertEqual(v.canonicalize('αב'),'ab');self.assertEqual(v.restore('ab'),'αב')
 def test_overlap_requires_full_permutation(self):
  v=View('ab',{'a':'x','b':'b'});self.assertEqual(v.canonicalize('xab'),'axb');self.assertEqual(len(set(v.canonicalize('xab'))),3)
 def test_cycle(self):
  v=View('abc',{'a':'b','b':'c','c':'a'});self.assertEqual(v.restore(v.canonicalize('abcxyz')),'abcxyz')
 def test_complement_is_deterministic(self):
  v=View('ab',{'a':'z','b':'x'});self.assertEqual(dict(v.raw_to_canonical),{'z':'a','x':'b','a':'x','b':'z'})
 def test_emissions_only(self):
  v=View('ab',{'a':'x','b':'b'});self.assertEqual(v.canonical_channel(('xa','xx'),(('ab','xa'),)),(('ax','aa'),(('ab','ax'),)))
 def test_incomplete_rejected(self):
  with self.assertRaises(ValueError):View('ab',{'a':'x'})
 def test_noninjective_rejected(self):
  with self.assertRaises(ValueError):View('ab',{'a':'x','b':'x'})
 def test_multicodepoint_rejected(self):
  with self.assertRaises(ValueError):View('ab',{'a':'xx','b':'y'})
 def test_bad_alphabet_rejected(self):
  with self.assertRaises(ValueError):View('aa',{'a':'x'})
 def test_immutable_snapshot(self):
  m={'a':'x','b':'y'};v=View('ab',m);m['a']='z';self.assertEqual(v.literal_map['a'],'x')
  with self.assertRaises(TypeError):v.literal_map['a']='z'
