import unittest
from fractions import Fraction
from src.statistics.selected_context import ARMS,selected_ranks,abstention_ratio
from src.models.known_key_context import WordModel,decode
from src.statistics.context_score import unigram_product
class SelectedTests(unittest.TestCase):
 def test_reselection_weakens(self):
  r={a:[Fraction(1)]*100 for a in ARMS};r['PREFIX'][0]=Fraction(3);r['BALANCED'][1]=Fraction(4);s,w,m=selected_ranks(r);self.assertEqual((s['naive_rank_numerator'],s['selection_aware_rank_numerator']),(1,2));self.assertEqual(w[1],['BALANCED'])
 def test_ties(self):
  r={a:[Fraction(1)]*100 for a in ARMS};s,w,m=selected_ranks(r);self.assertEqual((s['naive_rank_numerator'],s['selection_aware_rank_numerator']),(100,100));self.assertEqual(s['actual_winners'],ARMS)
 def test_fixed_winner(self):
  r={a:[Fraction(i+1)]*100 for i,a in enumerate(ARMS)};s,_,_=selected_ranks(r);self.assertEqual(s['displayed_winner'],'BIBLE');self.assertEqual(s['rank_change'],0)
 def test_formula(self):
  m=WordModel([['a','b'],['b']])
  for lengths in [[1],[4],[2,5],[1,1,1]]:
   ratio=Fraction(1)
   for n in lengths:cs=[['<UNK>']]*n;ratio*=Fraction(*decode(m,cs)['best_probability'])/unigram_product(m,cs)
   self.assertEqual(ratio,abstention_ratio(m.contexts['<BOS>'],len(lengths)))
 def test_empty_and_invalid(self):
  self.assertEqual(abstention_ratio(20,0),1)
  with self.assertRaises(ValueError):abstention_ratio(-1,1)
if __name__=='__main__':unittest.main()
