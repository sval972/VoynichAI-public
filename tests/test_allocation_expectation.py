import unittest,math,itertools
from fractions import Fraction
from src.statistics.allocation_expectation import hypergeometric_weights,expected_allocation_score
from src.statistics.page_allocation_controls import CountAllocationScorer,unique_binary_allocations
class AllocationExpectationTests(unittest.TestCase):
 def rows(self,words=('a','a','b','b')):return [dict(page='p'+str(i//2),folio_group='g',fold=0,token=w,base_nll_bits=1.) for i,w in enumerate(words)]
 def test_hand_distribution(self):self.assertEqual(hypergeometric_weights(4,2,2),[(0,Fraction(1,6)),(1,Fraction(2,3)),(2,Fraction(1,6))])
 def test_zero_population(self):self.assertEqual(hypergeometric_weights(0,0,0),[(0,Fraction(1))])
 def test_degenerate(self):self.assertEqual(hypergeometric_weights(8,8,3),[(3,Fraction(1))]);self.assertEqual(hypergeometric_weights(8,0,3),[(0,Fraction(1))])
 def test_exact_count_mean(self):
  for N in range(1,13):
   for K in range(N+1):
    for n in range(N+1):self.assertEqual(sum((m*p for m,p in hypergeometric_weights(N,K,n)),Fraction(0)),Fraction(n*K,N))
 def test_invalid_counts(self):
  for v in ((True,0,0),(3,4,1),(3,1,4),(-1,0,0),(3.,1,1)):
   with self.assertRaises(ValueError):hypergeometric_weights(*v)
 def test_exhaustive_binary_mean(self):
  r=self.rows();v=expected_allocation_score(r,'physical_group');s=CountAllocationScorer(r);a=[s.score(i,'physical_group') for i in unique_binary_allocations(r,'physical_group')];self.assertAlmostEqual(v['total_nll_bits'],math.fsum(math.fsum(z['page_nll_bits'].values()) for z in a)/len(a))
 def test_immobile_rare(self):
  r=[dict(page='p',folio_group='g',fold=0,token='a',base_nll_bits=9000.) for i in range(12)];v=expected_allocation_score(r,'physical_group');self.assertAlmostEqual(v['total_nll_bits'],CountAllocationScorer(r).score()['page_nll_bits']['p']);self.assertTrue(math.isfinite(v['total_nll_bits']))
 def test_length_strata(self):
  r=self.rows(('a','bb','a','bb'));v=expected_allocation_score(r,'physical_group');self.assertAlmostEqual(v['total_nll_bits'],math.fsum(CountAllocationScorer(r).score()['page_nll_bits'].values()))
 def test_input_immutable(self):
  r=self.rows();old=[dict(z) for z in r];expected_allocation_score(r,'development_fold');self.assertEqual(r,old)
 def test_scope_rejection(self):
  with self.assertRaises(ValueError):expected_allocation_score(self.rows(),'other')
if __name__=='__main__':unittest.main()
