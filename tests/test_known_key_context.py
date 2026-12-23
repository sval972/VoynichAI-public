import unittest,itertools
from fractions import Fraction
from src.models.known_key_context import WordModel,decode,segments,verse_key,UNK,BOS
class ContextTests(unittest.TestCase):
 def test_unigram_mass(self):
  m=WordModel([['a','b','a']]);self.assertEqual(sum(m.unigram(w) for w in ['a','b',UNK]),1)
 def test_bigram_mass(self):
  m=WordModel([['a','b','a']])
  for p in [BOS,'a','b',UNK]:self.assertEqual(sum(m.probability(p,w) for w in ['a','b',UNK]),1)
 def test_unseen_context(self):
  m=WordModel([['a','b']]);self.assertEqual(m.probability(UNK,'a'),m.unigram('a'))
 def test_outgoing_not_unigram(self):
  m=WordModel([['a','b']]);self.assertEqual(m.contexts['b'],0);self.assertEqual(m.words['b'],1)
 def test_bos_reset(self):
  m=WordModel([['a'],['b']]);self.assertEqual(m.contexts[BOS],2);self.assertEqual(m.transitions[('a','b')],0)
 def test_segments(self):self.assertEqual(segments(['a','b','c'],['x|GEN|1|0','x|GEN|1|2','x|EXO|1|0']),[('x|GEN|1',['a','b']),('x|EXO|1',['c'])])
 def test_invalid_id(self):
  with self.assertRaises(ValueError):verse_key('GEN|1')
 def test_mismatch(self):
  with self.assertRaises(ValueError):segments(['a'],[])
 def test_sentinel_collision(self):
  with self.assertRaises(AssertionError):WordModel([[UNK]])
 def test_unknown(self):self.assertEqual(decode(WordModel([['a']]),[[UNK]])['bigram'],[UNK])
 def test_context_changes_choice(self):
  m=WordModel([['x','pots']]*20+[['stop']]*21);r=decode(m,[['x'],['pots','stop']]);self.assertEqual(r['unigram'],['x','stop']);self.assertEqual(r['bigram'],['x','pots'])
 def test_ties(self):
  r=decode(WordModel([['a'],['b']]),[['a','b']]);self.assertEqual(r['optimal_paths'],2);self.assertEqual(r['bigram'],['a'])
 def test_exhaustive(self):
  m=WordModel([['a','b','b'],['b','a']]);cs=[['a','b']]*3;scored=[]
  for path in itertools.product(*cs):
   score=Fraction(1);prev=BOS
   for w in path:score*=m.probability(prev,w);prev=w
   scored.append((score,path))
  best=max(x[0] for x in scored);paths=[p for score,p in scored if score==best];r=decode(m,cs)
  self.assertEqual(r['bigram'],list(min(paths,key=lambda p:p[::-1])));self.assertEqual(r['optimal_paths'],len(paths));self.assertEqual(Fraction(*r['best_probability']),best)
 def test_independent_equal_path_ties(self):
  r=decode(WordModel([['a'],['b']]),[['a','b']]*4);self.assertEqual(r['optimal_paths'],16);self.assertEqual(r['bigram'],['a']*4)
