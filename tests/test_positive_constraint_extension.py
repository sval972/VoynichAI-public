import unittest,copy,math
from src.statistics.positive_constraint_extension import derive_extension

class PositiveExtensionTests(unittest.TestCase):
    def spec(self,**kw):
        s=dict(plaintext_words=[[0],[1],[0,1]],observed_option_groups=[['a']],unit_inventory=[0,1,2],atom_alphabet=list('abXYZ'),max_codeword_length=2);s.update(kw);return s
    def call(self,old=None,new=None,**kw):
        old=old or self.spec();new=new or dict(old,observed_option_groups=old['observed_option_groups']+[['b']]);p=dict(old_queries=[],new_queries=[],old_status='POSSIBLE',old_family='ORDINARY',target_family='ORDINARY',premise_id='SOURCE_FREE_FIXTURE',old_witness=dict(bindings=[[0,'a'],[1,'b']]));p.update(kw);return derive_extension(old,new,**p)
    def test_ordinary_negative_prefix(self):
        s=self.spec(plaintext_words=[[0]],observed_option_groups=[['a'],['b']]);r=self.call(s,old_status='IMPOSSIBLE',old_witness=None);self.assertEqual(r['status'],'IMPOSSIBLE');self.assertTrue(r['no_fresh_solver_call'])
    def test_unknown_never_negative(self):self.assertEqual(self.call(old_status='UNKNOWN_CENSORED',old_witness=None)['status'],'NEEDS_SEARCH')
    def test_positive_extension_recomputes_counts(self):
        r=self.call(new_queries=[[[1],'b']],old_witness=dict(bindings=[[0,'a'],[1,'b']],full_completion_count=-999));self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['witness']['full_completion_count'],28)
    def test_failed_seed_is_not_exclusion(self):self.assertEqual(self.call(old_witness=dict(bindings=[[0,'a']]))['status'],'NEEDS_SEARCH')
    def test_UDnegative_does_not_exclude_ordinary(self):
        s=self.spec(plaintext_words=[[0],[1],[2]],observed_option_groups=[['a'],['b'],['ab']]);self.assertEqual(self.call(s,new=s,old_status='IMPOSSIBLE',old_witness=None,old_family='FORMAL_UD')['status'],'NEEDS_SEARCH')
    def test_ordinary_negative_excludes_UD(self):
        s=self.spec(plaintext_words=[[0]],observed_option_groups=[['a'],['b']]);r=self.call(s,old_status='IMPOSSIBLE',old_witness=None,target_family='FORMAL_UD');self.assertEqual(r['status'],'IMPOSSIBLE');self.assertTrue(r['negative_certificate']['ordinary_negative_implies_formal_UD_negative'])
    def test_formal_UD_positive_fresh_completion(self):
        s=self.spec(plaintext_words=[[0],[1]],observed_option_groups=[['a'],['ab']]);r=self.call(s,new=s,old_family='FORMAL_UD',target_family='FORMAL_UD',old_witness=dict(bindings=[[0,'a'],[1,'ab']]));self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['witness']['fresh_singleton_UD_completion_lower_bound'],3)
    def test_nonUDseed_not_an_UDexclusion(self):
        s=self.spec(plaintext_words=[[0],[1],[2]],observed_option_groups=[['a'],['b'],['ab']]);r=self.call(s,new=s,target_family='FORMAL_UD',old_witness=dict(bindings=[[0,'a'],[1,'b'],[2,'ab']]));self.assertEqual(r['status'],'NEEDS_SEARCH')
    def test_weakened_group_or_removed_equation_rejected(self):
        with self.assertRaises(ValueError):self.call(new=self.spec(observed_option_groups=[['a','b']]))
        with self.assertRaises(ValueError):self.call(old_queries=[[[0],'a']],new_queries=[])
    def test_changed_model_and_unbound_premise_rejected(self):
        for field,value in [('atom_alphabet',list('abXY')),('unit_inventory',[0,1]),('max_codeword_length',1),('plaintext_words',[[0],[1]])]:
            s=self.spec();s[field]=value
            with self.assertRaises(ValueError):self.call(new=s)
        with self.assertRaises(ValueError):self.call(premise_id='')
    def test_bad_premise_key_and_scope(self):
        for key in [[[0,'a'],[1,'a']],[[0,'b']],[[True,'a']]]:
            with self.assertRaises(ValueError):self.call(old_witness=dict(bindings=key))
        with self.assertRaises(ValueError):self.call(old_status='IMPOSSIBLE')
        s=self.spec(atom_alphabet=list('ab'),plaintext_words=[[0],[1],[2]],observed_option_groups=[['a'],['b'],['ab']]);self.assertEqual(self.call(s,new=s,old_family='FORMAL_UD',target_family='FORMAL_UD',old_status='IMPOSSIBLE',old_witness=None)['status'],'NEEDS_SEARCH')
    def test_native_sized_original_domains_and_fresh_family(self):
        for size in [59,242]:
            alphabet=[chr(0xe000+i) for i in range(size)];s=self.spec(atom_alphabet=alphabet,plaintext_words=[[0],[1]],unit_inventory=list(range(37)),observed_option_groups=[[alphabet[0]]]);new=dict(s,observed_option_groups=s['observed_option_groups']+[[alphabet[1]]]);r=self.call(s,new,target_family='FORMAL_UD',old_witness=dict(bindings=[[0,alphabet[0]],[1,alphabet[1]]]));self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['witness']['full_completion_count'],math.perm(size+size*size-2,35));self.assertEqual(r['witness']['fresh_singleton_UD_completion_lower_bound'],math.perm(size-2,35))
