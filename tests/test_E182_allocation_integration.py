import unittest,math
from tools.E182_allocation_helpers import permutation_rng,contrast,movable_summary,PERMUTATIONS
from src.statistics.page_allocation_controls import shuffled_indices,CountAllocationScorer
class AllocationIntegrationTests(unittest.TestCase):
 def slots(self,words='aaabbb',onepage=False):return [dict(page='p0' if onepage else 'p'+str(i//3),folio_group='g0',fold=0,token=w,base_nll_bits=1.) for i,w in enumerate(words)]
 def test_seed_reproduction(self):
  s=self.slots();self.assertEqual(shuffled_indices(s,'physical_group',permutation_rng('fixed','physical_group')),shuffled_indices(s,'physical_group',permutation_rng('fixed','physical_group')))
 def test_scope_seed_distinction(self):self.assertNotEqual(permutation_rng('fixed','physical_group').getstate(),permutation_rng('fixed','development_fold').getstate())
 def test_tail_resolution_and_ties(self):
  x=contrast(1.,[2.]*PERMUTATIONS);self.assertEqual(x['conditional_tail'],.005);self.assertTrue(x['small_tail_prediction_pass']);self.assertEqual(contrast(1.,[1.]*PERMUTATIONS)['conditional_tail'],1.)
 def test_tail_count_contract(self):
  with self.assertRaises(ValueError):contrast(1.,[2.])
 def test_immobile_single_page(self):self.assertEqual(movable_summary(self.slots(onepage=True),'physical_group')['movable_slots'],0)
 def test_immobile_constant_words(self):self.assertEqual(movable_summary(self.slots('aaaaaa'),'physical_group')['movable_slots'],0)
 def test_movable_two_pages(self):
  z=movable_summary(self.slots(),'physical_group');self.assertEqual(z['movable_slots'],6);self.assertEqual(z['pages_with_movable_slots'],2)
 def test_total_vs_character_weighted_loss(self):
  s=self.slots();z=CountAllocationScorer(s).score();self.assertAlmostEqual(math.fsum(z['page_nll_bits'].values()),z['character_weighted_bits']*6)
if __name__=='__main__':unittest.main()
