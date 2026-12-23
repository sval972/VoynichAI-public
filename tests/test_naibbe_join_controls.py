import unittest
from src.statistics.naibbe_join_controls import expand_rendered,inverse_join,fixture_dictionary,outcome_category
class JoinControls(unittest.TestCase):
 def test_plain(self):self.assertEqual(expand_rendered('abc'),['abc'])
 def test_spaces_and_marker(self):self.assertEqual(expand_rendered('a bc*'),['abc'])
 def test_alternatives(self):self.assertEqual(expand_rendered('(ab|cd)'),['ab','cd'])
 def test_nested(self):self.assertEqual(expand_rendered('(a (bc|de)*|f)'),['abc','ade','f'])
 def test_concatenated_alts(self):self.assertEqual(expand_rendered('(a|b)(c|d)'),['ac','ad','bc','bd'])
 def test_duplicate(self):self.assertEqual(expand_rendered('(a|a)'),['a'])
 def test_unknown(self):self.assertEqual(expand_rendered('[?]'),[])
 def test_unclosed(self):
  with self.assertRaises(ValueError):expand_rendered('(ab|cd')
 def test_extra_close(self):
  with self.assertRaises(ValueError):expand_rendered('a)')
 def test_empty_alt(self):
  with self.assertRaises(ValueError):expand_rendered('(a|)')
 def test_invalid(self):
  with self.assertRaises(ValueError):expand_rendered('A')
 def test_marker_without_atom(self):
  with self.assertRaises(ValueError):expand_rendered('*a')
 def test_join_single_and_pair(self):self.assertEqual(inverse_join('xy',{'xy':{'c'},'x':{'a'},'y':{'b'}}),(['c'],['ab']))
 def test_join_multiple_splits(self):self.assertEqual(inverse_join('xyz',{'x':{'a'},'yz':{'b'},'xy':{'c'},'z':{'d'}}),([],['ab','cd']))
 def test_alias_deduplication(self):self.assertEqual(inverse_join('xy',{'x':{'a'},'y':{'b'}}),([],['ab']))
 def test_different_options(self):self.assertEqual(inverse_join('xy',{'x':{'a','c'},'y':{'b'}}),([],['ab','cb']))
 def test_empty_inverse(self):self.assertEqual(inverse_join('',{}),([],[]))
 def test_lexical_selection(self):
  b=[dict(active=True,v2_safe=True,plaintext='aa',prefix_code=p,suffix_code='s',ciphertext=p) for p in ('z','a')];self.assertEqual(fixture_dictionary([],b,['a'])[0]['ciphertext'],'a')
 def test_missing_selection(self):
  with self.assertRaises(ValueError):fixture_dictionary([],[],['a'])
 def test_categories(self):self.assertEqual([outcome_category(x,'a') for x in ([],['b'],['a'],['a','b'])],['unknown','wrong_only','unique_correct','ambiguous_with_truth'])
if __name__=='__main__':unittest.main()
