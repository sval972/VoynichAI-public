import unittest,copy,math
from fractions import Fraction
from src.statistics.exact_char_prior import fit_prior
from src.statistics.space_aware_key_search import search_space_aware,retained_frontier
from tools.E701_independent_matrix_prior import MatrixSpacePrior
from tools.E701_independent_space_replay import replay_space
from tools.E698_exhaustive_boundary_oracle import enumerate_renderings,result_from_rows

def model():return fit_prior(['AB A','B AB'],2,['A','B','C',' '])
def c(index,key,lo,hi,e=0):return dict(candidate_index=index,key_indices=[key],projected_text=chr(65+key),probability_interval=dict(lower_integer=lo,upper_integer=hi,binary_exponent=e))
def run(**kw):return search_space_aware(['x','y','x'],list('ABC'),model(),**dict(seed=1,restarts=2,steps=8,**kw))
class Tests(unittest.TestCase):
    def test_single_frontier(self):self.assertEqual(retained_frontier([c(0,0,1,1)])['retained_order_status'],'PROVEN_SINGLE_RETAINED_KEY')
    def test_dominance(self):self.assertEqual(retained_frontier([c(0,0,1,1),c(1,1,2,3)])['possible_best_retained'][0]['key_indices'],[1])
    def test_overlap(self):self.assertEqual(retained_frontier([c(0,0,1,3),c(1,1,2,4)])['retained_order_status'],'UNRESOLVED_RETAINED_ORDER')
    def test_ties_not_certified(self):self.assertEqual(len(retained_frontier([c(0,0,1,1),c(1,1,1,1)])['possible_best_retained']),2)
    def test_duplicate_key_scope(self):self.assertEqual(retained_frontier([c(0,0,1,1),c(1,0,1,1)])['retained_distinct_keys'],1)
    def test_duplicate_inconsistent(self):
        with self.assertRaises(ValueError):retained_frontier([c(0,0,1,1),c(1,0,2,2)])
    def test_touching_unresolved(self):self.assertEqual(len(retained_frontier([c(0,0,1,2),c(1,1,2,3)])['possible_best_retained']),2)
    def test_empty_frontier_reject(self):
        with self.assertRaises(ValueError):retained_frontier([])
    def test_exponent_frontier(self):self.assertEqual(retained_frontier([c(0,0,1,1,-10),c(1,1,1,1,0)])['possible_best_retained'][0]['key_indices'],[1])
    def test_bad_budget(self):
        with self.assertRaises(ValueError):search_space_aware(['x'],['A'],model(),1,0,1)
    def test_no_space_model(self):
        with self.assertRaises(ValueError):search_space_aware(['x'],['A'],fit_prior(['A'],2),1,1,1)
    def test_candidate_space_reject(self):
        with self.assertRaises(ValueError):search_space_aware(['x'],['A',' '],model(),1,1,1)
    def test_duplicate_alphabet_reject(self):
        with self.assertRaises(ValueError):search_space_aware(['x'],['A','A'],model(),1,1,1)
    def test_alphabet_capacity(self):
        with self.assertRaises(ValueError):search_space_aware(['x','y'],['A'],model(),1,1,1)
    def test_repeated_unit_map(self):
        r=search_space_aware(['x','x'],list('ABC'),model(),1,1,4);self.assertTrue(all(len(set(c['projected_text']))==1 for c in r['retained_candidates']))
    def test_no_padding(self):self.assertEqual(run()['observed_units'],2)
    def test_deterministic(self):self.assertEqual(run(),run())
    def test_singleton_alphabet(self):self.assertEqual(search_space_aware(['x','x'],['A'],model(),1,1,4)['possible_best_retained'][0]['projected_text'],'AA')
    def test_precision_fixed(self):self.assertEqual(run()['probability_precision_bits'],256)
    def test_bool_seed_reject(self):
        with self.assertRaises(ValueError):search_space_aware(['x'],['A'],model(),True,1,1)
    def test_empty_units_reject(self):
        with self.assertRaises(ValueError):search_space_aware([],['A'],model(),1,1,1)
    def test_unicode(self):
        m=fit_prior(['ا ب'],2,['ا','ب',' ']);self.assertEqual(search_space_aware(['x','y'],['ا','ب'],m,1,1,2)['observed_units'],2)
    def test_model_immutable(self):
        m=model();old=copy.deepcopy(m);search_space_aware(['x'],['A'],m,1,1,1);self.assertEqual(m,old)
    def test_matrix_single(self):
        expected=result_from_rows(enumerate_renderings('A',model()))['marginal_probability'];v=Fraction(int(expected['numerator']),int(expected['denominator']));self.assertAlmostEqual(MatrixSpacePrior(model()).log_mass('A'),math.log(v.numerator)-math.log(v.denominator),places=12)
    def test_matrix_multi(self):
        expected=result_from_rows(enumerate_renderings('ABABA',model()))['marginal_probability'];v=Fraction(int(expected['numerator']),int(expected['denominator']));self.assertAlmostEqual(MatrixSpacePrior(model()).log_mass('ABABA'),math.log(v.numerator)-math.log(v.denominator),places=12)
    def test_independent_replay(self):self.assertTrue(replay_space(['x','y','x'],list('ABC'),model(),run())['all_proposals_candidates_bounds_and_frontier_verified'])
    def test_no_global_claim(self):self.assertFalse(run()['global_optimum_proven'])
if __name__=='__main__':unittest.main()
