import unittest,copy
from fractions import Fraction
from src.statistics.distinct_language_mass import distinct_language_mass,edit_distance,meets_threshold
from src.statistics.exact_char_prior import ExactCharPrior,fit_prior,read_fraction
from src.corpus.supplied_context_lattice import build_lattice

def lit(s):return dict(kind='LETTER_OR_CHUNK',value=s)
def prior(order=2):return ExactCharPrior(fit_prior(['ab','a','bb'],order,'ab'))
def solve(codes,key,p=None,limit=100000):return distinct_language_mass(build_lattice(codes,key),p or prior(),limit)

class Tests(unittest.TestCase):
    def test_empty(self):self.assertEqual(read_fraction(solve([],{})['mass']),prior().score(''))
    def test_singleton(self):self.assertEqual(read_fraction(solve(['x'],{'x':[lit('A')]})['mass']),prior().score('a'))
    def test_duplicate(self):self.assertEqual(solve(['x'],{'x':[lit('A'),lit('A')]})['distinct_strings'],1)
    def test_two(self):self.assertEqual(solve(['x'],{'x':[lit('A'),lit('B')]})['distinct_strings'],2)
    def test_epsilon(self):self.assertEqual(solve(['x'],{'x':[dict(kind='SPACE_OUTPUT',value='SPACE')]})['distinct_strings'],1)
    def test_prefix_acceptance(self):
        p=prior();r=solve(['x'],{'x':[lit('A'),lit('AB')]},p)
        self.assertEqual(read_fraction(r['mass']),p.score('a')+p.score('ab'))
    def test_overlapping_chunks(self):
        r=solve(['x','x'],{'x':[lit('A'),lit('AA')]});self.assertEqual(r['distinct_strings'],3)
    def test_repeated_memory(self):
        r=solve(['x',':'],{'x':[lit('B'),lit('K')],':':[dict(kind='CONTEXT_OPERATOR',value='REPEAT_PREVIOUS_CONSONANT')]});self.assertEqual(r['distinct_strings'],2)
    def test_unknown(self):self.assertEqual(solve(['u'],{})['status'],'ABSTAIN_PARTIAL')
    def test_state_censor(self):self.assertEqual(solve(['x'],{'x':[lit('AB')]},limit=1)['status'],'CENSORED_STATE_LIMIT')
    def test_invalid_limit(self):
        with self.assertRaises(ValueError):solve([],{},limit=0)
    def test_immutability(self):
        l=build_lattice(['x'],{'x':[lit('AB'),lit('B')]});old=copy.deepcopy(l);distinct_language_mass(l,prior());self.assertEqual(old,l)
    def test_order_zero(self):
        p=prior(0);self.assertEqual(read_fraction(solve(['x'],{'x':[lit('A'),lit('B')]},p)['mass']),p.score('a')+p.score('b'))
    def test_unseen_context(self):
        p=prior();self.assertEqual(read_fraction(solve(['x'],{'x':[lit('KK')]},p)['mass']),p.score('kk'))
    def test_threshold_equality(self):self.assertTrue(meets_threshold(Fraction(9),Fraction(10),9,10))
    def test_threshold_below(self):self.assertFalse(meets_threshold(Fraction(89,10),Fraction(10),9,10))
    def test_distance(self):self.assertEqual(edit_distance('kitten','sitting'),3)
    def test_empty_distance(self):self.assertEqual(edit_distance('','abc'),3)
    def test_distance_identity(self):self.assertEqual(edit_distance('aä','aä'),0)
    def test_bad_threshold(self):
        with self.assertRaises(ValueError):meets_threshold(Fraction(1),Fraction(0),9,10)
