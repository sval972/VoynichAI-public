import unittest
from src.statistics.fixed_length_support import compile_fixed_lengths,decide_fixed_length_tables
from src.statistics.finite_support_table_bitset_decision import decide_tables

def spec(words=None,groups=None,units=None,alphabet=None,L=2):
    return dict(plaintext_words=[[0],[1]] if words is None else words,
                observed_option_groups=[['a']] if groups is None else groups,
                unit_inventory=[0,1] if units is None else units,
                atom_alphabet=list('ab') if alphabet is None else alphabet,max_codeword_length=L)

class FixedLengthTests(unittest.TestCase):
    def test_profile_capacity_not_parent_exclusion(self):
        s=spec(words=[[0]],units=[0,1,2]);t=compile_fixed_lengths(s,[1,1,1]);self.assertTrue(t['profile_capacity_impossible']);r=decide_fixed_length_tables(s['unit_inventory'],s['atom_alphabet'],[[[[0,'a']]]],[1,1,1]);self.assertEqual(r['status'],'IMPOSSIBLE');self.assertEqual(r['parent_status'],'NOT_INFERRED');self.assertEqual(decide_tables(s['unit_inventory'],s['atom_alphabet'],[[[[0,'a']]]])['status'],'POSSIBLE')
    def test_unused_both_lengths_and_counts(self):
        r=decide_fixed_length_tables([0,1,2],list('ab'),[],[1,2,2]);self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['witness']['profile_completion_count'],24);self.assertEqual(r['witness']['parent_unrestricted_completion_count'],120);self.assertEqual([len(v) for u,v in r['witness']['full_key']],[1,2,2])
    def test_nonconsecutive_units(self):
        s=spec(words=[[2,7]],groups=[['aab']],units=[2,7]);t=compile_fixed_lengths(s,[2,1]);self.assertEqual(t['tables'][0]['rows'][0]['bindings'],[[2,'aa'],[7,'b']])
    def test_repeated_unit_consistency(self):
        bad=compile_fixed_lengths(spec(words=[[0,0]],groups=[['abac']],units=[0],alphabet=list('abc')),[2]);good=compile_fixed_lengths(spec(words=[[0,0]],groups=[['abab']],units=[0]),[2]);self.assertEqual(bad['rows'],0);self.assertEqual(good['tables'][0]['rows'][0]['bindings'],[[0,'ab']])
    def test_code_ownership(self):
        t=compile_fixed_lengths(spec(words=[[0,1]],groups=[['aa']]),[1,1]);self.assertEqual(t['tables'][0]['rows'],[])
    def test_literal_support_indices(self):
        t=compile_fixed_lengths(spec(words=[[0],[1,1],[0,1]],groups=[['a','bbbb','abb']]),[1,2]);by={tuple(map(tuple,r['bindings'])):r['supports'] for r in t['tables'][0]['rows']};self.assertEqual(by[((0,'a'),)],[[0,0]]);self.assertEqual(by[((1,'bb'),)],[[1,1]]);self.assertEqual(by[((0,'a'),(1,'bb'))],[[2,2]])
    def test_malformed_profiles(self):
        for lengths in [[1],[1,True],[1,3],[0,2]]:
            with self.assertRaises(ValueError):compile_fixed_lengths(spec(),lengths)
        with self.assertRaises(ValueError):compile_fixed_lengths(spec(L=1),[1,2])
    def test_malformed_profile_rows(self):
        for groups in [[[[[0,'aa']]]],[[[[0,'a'],[0,'b']]]],[[[[0,'a'],[1,'a']]]]]:
            with self.assertRaises(ValueError):decide_fixed_length_tables([0,1],list('ab'),groups,[1,1])
    def test_L1_scope(self):
        s=spec(words=[[0,1]],groups=[['ab']],L=1);t=compile_fixed_lengths(s,[1,1]);r=decide_fixed_length_tables([0,1],list('ab'),[[x['bindings'] for x in t['tables'][0]['rows']]],[1,1],max_codeword_length=1);self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['witness']['profile_completion_count'],1)
    def test_compiler_caps_are_honest(self):
        s=spec(groups=[['a','b']]);self.assertEqual(compile_fixed_lengths(s,[1,1],max_pairs=1)['status'],'CENSORED');self.assertEqual(compile_fixed_lengths(s,[1,1],max_rows_per_group=1)['status'],'CENSORED');self.assertEqual(compile_fixed_lengths(s,[1,1],max_seconds=1e-12)['status'],'CENSORED');self.assertEqual(compile_fixed_lengths(spec(words=[[0]],units=[0,1,2]),[1,1,1],max_seconds=1e-12)['status'],'CENSORED');self.assertEqual(decide_fixed_length_tables([0,1,2],list('ab'),[],[1,1,1],max_seconds=1e-12)['status'],'UNKNOWN_CENSORED')
    def test_search_censor_not_negative(self):
        r=decide_fixed_length_tables([0,1],list('ab'),[[[[0,'a']]],[[[1,'b']]]],[1,1],max_nodes=1);self.assertEqual(r['status'],'UNKNOWN_CENSORED');self.assertEqual(r['parent_status'],'NOT_INFERRED')
    def test_empty_vocabulary_and_vacuous_groups(self):
        self.assertEqual(compile_fixed_lengths(spec(words=[]),[1,2])['rows'],0);r=decide_fixed_length_tables([0,1],list('ab'),[],[1,2]);self.assertEqual(r['witness']['profile_completion_count'],8);self.assertEqual(r['witness']['parent_unrestricted_completion_count'],30)

if __name__=='__main__':unittest.main()
