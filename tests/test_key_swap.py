import unittest
from src.statistics.key_swap import bag,swap_bag,choose,score,compare
class KeySwapTests(unittest.TestCase):
 def test_involution(self):
  b=bag('aabcc');self.assertEqual(swap_bag(swap_bag(b,('a','b')),('a','b')),b)
 def test_equal_counts(self):self.assertEqual(swap_bag(bag('ab'),('a','b')),bag('ab'))
 def test_absent(self):self.assertEqual(swap_bag(bag('aa'),('x','y')),bag('aa'))
 def test_repeated(self):self.assertEqual(swap_bag(bag('aab'),('a','b')),bag('abb'))
 def test_partition(self):
  b=bag('aabcc');s=swap_bag(b,('a','b'));self.assertEqual(sorted(n for c,n in b),sorted(n for c,n in s))
 def test_unicode(self):self.assertEqual(swap_bag(bag('מלך'),('ך','כ')),bag('מלכ'))
 def test_frequency_tie(self):self.assertEqual(choose([dict(word='stop',fit_count=2),dict(word='pots',fit_count=2)]),'pots')
 def test_frequency_unequal(self):self.assertEqual(choose([dict(word='stop',fit_count=3),dict(word='pots',fit_count=2)]),'stop')
 def test_wrong_key_higher_hits(self):
  lex={bag('a'):[dict(word='a',fit_count=1)]};base=score({'a':1,'b':2},lex);wrong=score({'a':1,'b':2},lex,('a','b'));self.assertEqual((base['hits'],base['correct']),(1,1));self.assertEqual((wrong['hits'],wrong['correct']),(2,0))
 def test_tied_changed(self):
  lex={bag('a'):[dict(word='a',fit_count=1)],bag('b'):[dict(word='b',fit_count=1)]};base=score({'a':1},lex);wrong=dict(pair=['a','b'],**score({'a':1},lex,('a','b')));self.assertEqual(compare(base,[wrong])['comparison']['tied_changed'],1)
 def test_invisible_comparison(self):
  base=dict(n=1,hits=0,correct=0,changed_bags=0);wrong=dict(pair=['a','b'],**base);self.assertEqual(compare(base,[wrong])['comparison']['invisible'],1)
 def test_empty_candidate(self):self.assertEqual(choose([]),'<UNK>')
