import unittest,itertools
from fractions import Fraction
from collections import Counter
from src.statistics.exact_similarity import law,prob,aggregate,compute
from src.statistics.conditional_similarity import edit_category
A=tuple('a00z');B=tuple('a01z');C=tuple('a12z')
class ExactSimilarityTests(unittest.TestCase):
 def test_same_cell_duplicates_exhaustive(self):
  forms=[A,A,B,C];counts=Counter()
  for perm in itertools.permutations(range(4)):counts[edit_category(forms[perm[0]],forms[perm[1]])]+=1
  x=law(forms,forms,True)
  for i in range(3):self.assertEqual(Fraction(x['numerators'][i],x['denominator']),Fraction(counts[i],24))
 def test_different_cells_exhaustive(self):
  a=[A,A,B];b=[A,C];counts=Counter()
  for p in itertools.permutations(a):
   for q in itertools.permutations(b):counts[edit_category(p[0],q[0])]+=1
  x=law(a,b)
  for i in range(3):self.assertEqual(Fraction(x['numerators'][i],x['denominator']),Fraction(counts[i],12))
 def test_same_cell_not_independent(self):
  x=law([A,B],[A,B],True);y=law([A,B],[A,B]);self.assertEqual(prob(x,'equal'),0);self.assertEqual(prob(y,'equal'),Fraction(1,2))
 def test_duplicate_occurrences_can_repeat(self):self.assertEqual(prob(law([A,A,B],[A,A,B],True),'equal'),Fraction(1,3))
 def test_immutable(self):self.assertEqual(prob(law([A,A],[A,A],True),'equal'),1)
 def test_invalid(self):
  with self.assertRaises(ValueError):law([A],[A],True)
  with self.assertRaises(ValueError):law([],[A])
  with self.assertRaises(ValueError):law([A,B],[A,C],True)
 def test_atomic(self):self.assertEqual(law([('ab',)],[('a','b')])['numerators'],[0,0,1])
 def test_exact_aggregation(self):
  rows=[{'group':'g1','observed_category':0,**law([A,A],[A,B])},{'group':'g2','observed_category':2,**law([A,C],[A,B])},{'group':'g2','observed_category':1,**law([A,C],[A,B])}];x=aggregate(rows)
  self.assertEqual(x['aggregate']['equal_group']['equal']['observed']['value'],.5);self.assertEqual(x['aggregate']['pair_weighted']['equal']['observed']['value'],1/3)
  for w in x['aggregate'].values():
   q=lambda e,k:Fraction(w[e][k]['numerator'],w[e][k]['denominator'])
   for k in ['observed','expected','residual']:self.assertEqual(q('near',k),q('equal',k)+q('one',k))
 def test_metric_support(self):
  row={'group':'g','observed_category':1,**law([A,B],[A,B])};x=aggregate([row]);self.assertEqual(x['support']['near']['mutable_pairs'],0);self.assertEqual(x['support']['equal']['mutable_pairs'],1)
 def test_recipient_identity(self):
  rec=[{'folio_group':'g','units':[A,A,B],'tokens':['a00z','a00z','a01z']}];cells=[{'indices':[0,1,2]}];rows,n=compute(rec,cells);self.assertEqual(n,1);self.assertEqual([(x['a'],x['b']) for x in rows],[(0,1),(1,2)])
if __name__=='__main__':unittest.main()
