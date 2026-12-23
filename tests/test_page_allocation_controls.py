import unittest,math,random,itertools
from collections import Counter
from src.statistics.page_allocation_controls import CountAllocationScorer,shuffled_indices,check_indices,unique_binary_allocations,checked_slots
from src.statistics.prequential_cache import PrequentialLengthCache

def slots(words=('a','a','b','b')):return [dict(page='p'+str(i//2),folio_group='g'+str(i//4),fold=0,token=w,base_nll_bits=1.) for i,w in enumerate(words)]
class PageAllocationTests(unittest.TestCase):
 def test_count_matches_sequence(self):
  r=slots();s=CountAllocationScorer(r).score();c={};bits=[]
  for row in r:
   cache=c.setdefault(row['page'],PrequentialLengthCache());bits.append(cache.predict_and_observe(row['token'],1)['nll_bits'])
  self.assertAlmostEqual(s['character_weighted_bits'],math.fsum(bits)/4)
 def test_exact_allocations_unique_complete(self):
  r=slots();a=list(unique_binary_allocations(r,'development_fold'));self.assertEqual(len(a),6);self.assertEqual(len({tuple(r[j]['token'] for j in z) for z in a}),6)
  for z in a:check_indices(r,z,'development_fold')
 def test_onepoint_allocations(self):self.assertEqual(len(list(unique_binary_allocations(slots(('a',)*4),'physical_group'))),1)
 def test_scopes_distinct(self):
  r=slots(('a',)*4+('b',)*4);self.assertEqual(len(list(unique_binary_allocations(r,'physical_group'))),1);self.assertEqual(len(list(unique_binary_allocations(r,'development_fold'))),70)
 def test_shuffle_preserves_strata_and_lengths(self):
  r=slots(('a','bb','b','cc','a','bb','b','cc'));a=shuffled_indices(r,'physical_group',random.Random(1));check_indices(r,a,'physical_group');self.assertEqual(Counter(a),Counter(range(8)))
 def test_invalid_donors_and_scope(self):
  r=slots()
  for index in ([0,0,2,3],[0,1,2],[0,1,2,True]):
   with self.assertRaises(ValueError):check_indices(r,index)
  with self.assertRaises(ValueError):shuffled_indices(r,'unknown',random.Random(1))
 def test_fold_group_base_consistency(self):
  for field,value in (('fold',1),('base_nll_bits',2)):
   r=slots();r[1][field]=value
   with self.assertRaises(ValueError):checked_slots(r)
 def test_input_not_mutated_or_retained(self):
  r=slots();s=CountAllocationScorer(r);before=s.score();r[0]['token']='c';self.assertEqual(s.score(),before)
 def test_order_invariance(self):
  r=slots(('a','b','b','a'));s=CountAllocationScorer(r);a=s.score();b=s.score([1,0,3,2]);self.assertEqual(a,b)
 def test_tiny_total_normalization(self):
  total=math.fsum(2**(-4*CountAllocationScorer(slots(w)).score()['character_weighted_bits']) for w in itertools.product(('a','b'),repeat=4));self.assertAlmostEqual(total,1.)
 def test_rare_and_long_prefix_factors(self):
  for b,N in ((9000,2),(1,2048)):
   r=[dict(page='p',folio_group='g',fold=0,token='a',base_nll_bits=b) for i in range(N)];value=CountAllocationScorer(r).score()['page_nll_bits']['p'];cache=PrequentialLengthCache();ref=math.fsum(cache.predict_and_observe('a',b)['nll_bits'] for i in range(N));self.assertLess(abs(value-ref),1e-10)
if __name__=='__main__':unittest.main()
