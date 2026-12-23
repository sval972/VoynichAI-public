import unittest,copy,math
from src.statistics.exact_char_prior import fit_prior
from src.statistics.unanchored_literal_search import CipherFactors,search_unanchored
from tools.E696_independent_search import DirectLogPrior,replay

def model(alphabet='ABC'):return fit_prior(['ABACAB','BCABAC'],2,alphabet)
def factors(units=['x','y','x'],alphabet=['A','B','C']):return CipherFactors(units,alphabet,model())
class Tests(unittest.TestCase):
    def test_nonempty_units(self):
        with self.assertRaises(ValueError):factors([])
    def test_opaque_labels(self):self.assertEqual(factors(['long_opaque']).n,1)
    def test_duplicate_alphabet(self):
        with self.assertRaises(ValueError):factors(alphabet=['A','A'])
    def test_alphabet_chunks(self):
        with self.assertRaises(ValueError):factors(alphabet=['AB'])
    def test_alphabet_unknown(self):
        with self.assertRaises(ValueError):factors(alphabet=['Z'])
    def test_too_many_units(self):
        with self.assertRaises(ValueError):factors(['a','b','c','d'])
    def test_order_fixed(self):
        with self.assertRaises(ValueError):CipherFactors(['a'],['A'],fit_prior(['A'],0))
    def test_injective_key(self):
        with self.assertRaises(ValueError):factors().text([0,0])
    def test_no_padding(self):
        with self.assertRaises(ValueError):factors().text([0,1,2])
    def test_invalid_letter(self):
        with self.assertRaises(ValueError):factors().text([0,3])
    def test_decode(self):self.assertEqual(factors().text([1,0]),'BAB')
    def test_swap(self):self.assertEqual(factors().proposal((0,1),0,1)[0],(1,0))
    def test_unused_replacement(self):self.assertEqual(factors().proposal((0,1),0,2)[0],(2,1))
    def test_noop(self):self.assertEqual(factors().proposal((0,1),0,0),((0,1),[]))
    def test_direct_log(self):self.assertAlmostEqual(factors().log_score([0,1]),DirectLogPrior(model()).score('ABA'),places=12)
    def test_delta(self):
        f=factors();old=f.contributions((0,1));d,k,_=f.delta((0,1),old,0,2);self.assertAlmostEqual(d,f.log_score(k)-f.log_score((0,1)),places=12)
    def test_bos_eos(self):self.assertEqual(sum(factors().weights),4)
    def test_repeat_factor(self):self.assertLess(len(factors(['x']*20).factors),21)
    def test_frequency_key_legal(self):self.assertEqual(len(set(factors().frequency_key())),2)
    def test_deterministic(self):self.assertEqual(search_unanchored(['x','y'],list('ABC'),model(),4,2,8),search_unanchored(['x','y'],list('ABC'),model(),4,2,8))
    def test_exact_candidates_and_replay(self):
        r=search_unanchored(['x','y','x'],list('ABC'),model(),9,3,120);self.assertTrue(replay(['x','y','x'],list('ABC'),model(),r)['all_proposals_decisions_candidates_verified'])
    def test_singleton_alphabet(self):
        r=search_unanchored(['x','x'],['A'],model(),1,1,5);self.assertEqual(r['best_retained_distinct_strings'],['AA'])
    def test_invalid_budget(self):
        with self.assertRaises(ValueError):search_unanchored(['x'],['A'],model(),1,0,1)
    def test_bad_temperature(self):
        with self.assertRaises(ValueError):search_unanchored(['x'],['A'],model(),1,1,1,T_start=math.inf)
    def test_no_global_claim(self):self.assertFalse(search_unanchored(['x'],['A'],model(),1,1,1)['global_optimum_proven'])
    def test_immutability(self):
        u=['x','y'];a=list('ABC');m=model();old=copy.deepcopy((u,a,m));search_unanchored(u,a,m,1,1,1);self.assertEqual((u,a,m),old)
if __name__=='__main__':unittest.main()
