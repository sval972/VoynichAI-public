import unittest
from fractions import Fraction
from src.models.known_key_context import WordModel,decode
from src.statistics.context_score import unigram_product,ranks,normalized_log_ratio,rational_hash,rank_summary
class ContextScoreTests(unittest.TestCase):
 def test_unigram_invariance(self):
  m=WordModel([['a','b','a']]);cs=[['a','b'],['<UNK>'],['b']];self.assertEqual(unigram_product(m,cs),unigram_product(m,list(reversed(cs))))
 def test_all_unk_ties(self):
  m=WordModel([['a','b']]);cs=[['<UNK>']]*3;d=decode(m,cs);p=Fraction(*d['best_probability']);r=ranks([p]*100,unigram_product(m,cs),3);self.assertEqual((r['rank_numerator'],r['equal'],r['all_tied']),(100,99,True))
 def test_exact_rank(self):
  r=ranks([Fraction(1,2)]+[Fraction(1,3)]*98+[Fraction(1,2)],Fraction(1,4),1);self.assertEqual((r['greater'],r['equal'],r['less'],r['rank_numerator']),(0,1,98,2))
 def test_singleton_order(self):
  m=WordModel([['a','b']]*20);natural=Fraction(*decode(m,[['a'],['b']])['best_probability']);reverse=Fraction(*decode(m,[['b'],['a']])['best_probability']);self.assertGreater(natural,reverse)
 def test_no_targets(self):
  # The decoder and score use candidate lists and fitted counts only.
  m=WordModel([['a','b']]);cs=[['a','b']];self.assertEqual(decode(m,cs),decode(m,[list(cs[0])]))
 def test_log_and_hash(self):
  self.assertAlmostEqual(normalized_log_ratio(Fraction(1,4),Fraction(1,4),2),0);self.assertEqual(rational_hash(Fraction(2,4)),rational_hash(Fraction(1,2)));self.assertIsNone(normalized_log_ratio(Fraction(1),Fraction(1),0))
 def test_histogram(self):
  rr=[ranks([Fraction(2)]+[Fraction(1)]*99,Fraction(1),1),ranks([Fraction(1)]*100,Fraction(1),1)];s=rank_summary(rr);self.assertEqual((s['beats_all_99'],s['all_tied']),(1,1))
if __name__=='__main__':unittest.main()
