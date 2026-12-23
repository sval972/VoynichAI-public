import unittest,copy
from fractions import Fraction as F
from itertools import product
from tools.E246_supplied_length_key_helpers import validate,possible,solve
from src.statistics.compiled_length_channel_key import CompiledLengthChannelKey
BOOK={'x':['a','b'],'y':['c'],'xx':['aa','b'],'xy':['ac']}
LETTERS=list('abc');W={p:F(1) for n in (1,2,3) for p in product('abc',repeat=n)}
def request():return dict(request_id='opaque',book=BOOK,streams=[['x']]*4,rate='0',lengths=[1]*4)
def execute(r):return solve(r,LETTERS,{'LA':W,'EN':W},{'LA':[2,1,1],'EN':[2,1,1]},[[0,1,2],[1,2,0],[2,0,1]],3)
class LengthKeyInterface(unittest.TestCase):
    def test_valid(self):self.assertEqual(validate(request(),LETTERS)[3],(1,1,1,1))
    def test_truth_rejected(self):
        r=request();r['truth']='secret'
        with self.assertRaises(ValueError):validate(r,LETTERS)
    def test_label_rejected(self):
        r=request();r['language']='EN'
        with self.assertRaises(ValueError):validate(r,LETTERS)
    def test_missing_length_rejected(self):
        r=request();del r['lengths']
        with self.assertRaises(ValueError):validate(r,LETTERS)
    def test_boolean_length_rejected(self):
        r=request();r['lengths'][0]=True
        with self.assertRaises(ValueError):validate(r,LETTERS)
    def test_wrong_shape(self):
        r=request();r['lengths']=[1]
        with self.assertRaises(ValueError):validate(r,LETTERS)
    def test_negative_length(self):
        r=request();r['lengths'][0]=-1
        with self.assertRaises(ValueError):validate(r,LETTERS)
    def test_original_payload_preserved(self):
        r=request();before=copy.deepcopy(r);execute(r);self.assertEqual(r,before)
    def test_length_support_not_unrestricted(self):
        u={a:F(1) for a in LETTERS};v={p:F(1) for p in product(LETTERS,repeat=2)};g=CompiledLengthChannelKey(BOOK,u,v,F(0),[['xx']],[1]);self.assertEqual(possible(g),[1])
    def test_readings_obey_supplied_length(self):
        r=execute(request());self.assertTrue(all(len(p['selected_plaintext'])==1 for p in r['selected_records']))
    def test_ambiguous_model_explicit(self):self.assertIsNone(execute(request())['selected_model'])
    def test_unreadable_explicit(self):
        r=request();r['lengths']=[0]*4;s=execute(r);self.assertEqual(s['selected_score'],0);self.assertFalse(s['all_conditional_converged']);self.assertEqual(s['possible_basis_symbols'],[])
if __name__=='__main__':unittest.main()
