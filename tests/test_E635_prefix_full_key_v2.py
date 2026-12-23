import unittest,itertools
from tools.E635_prefix_full_key_v2 import retain_formal_full_key
from tools.E626_independent_literals import certificate,ud

class PrefixFullKeyTests(unittest.TestCase):
    def spec(self,alphabet='abcd'):return dict(unit_inventory=[0,1,2],atom_alphabet=list(alphabet),max_codeword_length=2,plaintext_words=[[0]],observed_option_groups=[['a']])
    def test_unobserved_atoms_not_reassigned(self):
        key={0:'a',1:'b'};f=dict(full_bindings=[[0,'a'],[1,'b'],[2,'c']],UD_completion_lower_bound=4);r=retain_formal_full_key(key,self.spec(),f);self.assertEqual(r['full_bindings'],f['full_bindings']);self.assertEqual(r['UD_completion_lower_bound'],1)
    def test_none_does_not_invent_padding(self):self.assertIsNone(retain_formal_full_key({0:'a'},self.spec(),None))
    def test_full_and_consistent_required(self):
        for f in [dict(full_bindings=[[0,'a'],[1,'b']]),dict(full_bindings=[[0,'a'],[1,'c'],[2,'d']])]:
            with self.assertRaises(AssertionError):retain_formal_full_key({0:'a',1:'b'},self.spec(),f)
    def test_nonUD_refused(self):
        with self.assertRaises(AssertionError):retain_formal_full_key({0:'a'},self.spec(),dict(full_bindings=[[0,'a'],[1,'aa'],[2,'b']]))
    def test_wrong_alphabet_refused(self):
        with self.assertRaises(AssertionError):retain_formal_full_key({0:'a'},self.spec(),dict(full_bindings=[[0,'a'],[1,'b'],[2,'x']]))
    def test_exhaustive_full_codebooks(self):
        pool=['a','b','aa','ab','ba','bb'];count=0;positive=0
        for values in itertools.permutations(pool,3):
            full=dict(enumerate(values));s=dict(self.spec('ab'),observed_option_groups=[[full[0]]]);key={0:full[0],1:full[1]};source=dict(full_bindings=[[u,full[u]] for u in full])
            if ud(list(full.values())):
                r=retain_formal_full_key(key,s,source);self.assertEqual(certificate(dict(r['full_bindings']),s)['full_completion_count'],1);positive+=1
            count+=1
        self.assertEqual(count,120);self.assertGreater(positive,0)

if __name__=='__main__':unittest.main()
