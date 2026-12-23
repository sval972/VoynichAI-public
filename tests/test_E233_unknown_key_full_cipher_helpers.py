import unittest
from fractions import Fraction as F
from itertools import product
from tools.E233_unknown_key_full_cipher_helpers import validate_request,uniform_first,initial_keys,possible_symbols,solve
from src.statistics.compiled_channel_key import CompiledChannelKey
BOOK={'x':['a','b'],'y':['c'],'xx':['aa','b'],'xy':['ac']};L=list('abc');COMMON=[[0,1,2],[1,2,0],[2,0,1]]
def request(rate='0.03'):return dict(request_id='opaque',book=BOOK,streams=[['xx','y'] for _ in range(4)],rate=rate)
def weights():return {p:F(1) for n in (1,2,3) for p in product('abc',repeat=n)}
class Full(unittest.TestCase):
    def test_exact_fields(self):self.assertEqual(validate_request(request(),L)[1],F(3,100))
    def test_source_label_rejected(self):
        r=request();r['language']='LA'
        with self.assertRaises(ValueError):validate_request(r,L)
    def test_truth_rejected(self):
        r=request();r['truth']='aac'
        with self.assertRaises(ValueError):validate_request(r,L)
    def test_rate_rejected(self):
        for rate in ('1',.03,None):
            with self.assertRaises(ValueError):validate_request(request(rate),L)
    def test_stream_count(self):
        r=request();r['streams']=r['streams'][:3]
        with self.assertRaises(ValueError):validate_request(r,L)
    def test_missing_alphabet(self):
        r=request();r['book']={'x':['a','b']}
        with self.assertRaises(ValueError):validate_request(r,L)
    def test_uniform_reading_positive(self):self.assertIsInstance(uniform_first(request(),L),str)
    def test_frequency_uses_first_reading(self):self.assertEqual(initial_keys('abb',L,[10,20,30],COMMON)[0],[1,2,0])
    def test_common_starts_unchanged(self):self.assertEqual(initial_keys('abb',L,[10,20,30],COMMON)[1:],COMMON)
    def test_common_invalid(self):
        with self.assertRaises(ValueError):initial_keys('a',L,[1,2,3],[[0,1,2]])
    def test_freq_invalid(self):
        with self.assertRaises(ValueError):initial_keys('a',L,[True,2,3],COMMON)
    def test_possible_only_successful_paths(self):
        g=CompiledChannelKey(BOOK,{a:F(1) for a in L},{p:F(1) for p in product(L,repeat=2)},0,[['y']]);self.assertEqual(possible_symbols(g),[2])
    def test_possible_missing_suffix_empty(self):
        g=CompiledChannelKey(BOOK,{a:F(1) for a in L},{p:F(1) for p in product(L,repeat=2)},0,[['xz']]);self.assertEqual(possible_symbols(g),[])
    def test_possible_reading_alternatives_retained(self):
        g=CompiledChannelKey(BOOK,{a:F(1) for a in L},{p:F(1) for p in product(L,repeat=2)},F(3,100),[['xx','y']]);self.assertEqual(possible_symbols(g),[0,1,2])
    def test_model_tie_preserved(self):
        w=weights();s=solve(request(),L,{'LA':w,'EN':w},{'LA':[1,1,1],'EN':[1,1,1]},COMMON,20);self.assertIsNone(s['selected_model']);self.assertTrue(s['model_identity_ambiguous']);self.assertEqual(s['winning_models'],['EN','LA'])
    def test_model_own_frequency_start(self):
        w=weights();s=solve(request(),L,{'LA':w,'EN':w},{'LA':[3,2,1],'EN':[1,2,3]},COMMON,20);self.assertNotEqual(s['candidate_models']['LA']['initial_keys'][0],s['candidate_models']['EN']['initial_keys'][0]);self.assertEqual(s['candidate_models']['LA']['initial_keys'][1:],s['candidate_models']['EN']['initial_keys'][1:])
if __name__=='__main__':unittest.main()
