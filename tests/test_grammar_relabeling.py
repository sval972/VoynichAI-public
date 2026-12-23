import unittest
from itertools import permutations
from collections import Counter
from src.statistics.grammar_relabeling import analyze_presentation
def brute(alphabet,words,rules):
    out=[]
    for p in permutations(range(len(alphabet))):
        mapped=lambda s:''.join(alphabet[p[alphabet.index(c)]] for c in s)
        if {mapped(w) for w in words}==set(words) and Counter(tuple(mapped(s) for s in r) for r in rules)==Counter(tuple(r) for r in rules):out.append(list(p))
    return out
class TestGrammarRelabeling(unittest.TestCase):
    def test_asymmetric_presentation(self):
        r=analyze_presentation('ab',['a','ab','bb'],[]);self.assertEqual(r['summary']['active_group_order_exact'],'1');self.assertEqual(r['exact_orbits'],[[0],[1]])
    def test_word_symmetry(self):self.assertEqual(analyze_presentation('ab',['ab','ba'],[])['summary']['active_group_order_exact'],'2')
    def test_same_profiles_not_all_permutations(self):
        r=analyze_presentation('abc',['ab','bc','ca'],[]);self.assertEqual(r['summary']['active_candidate_bound'],'6');self.assertEqual(r['summary']['active_group_order_exact'],'3');self.assertEqual(sorted(r['active_maps']),brute('abc',['ab','bc','ca'],[]))
    def test_rule_field_breaks_symmetry(self):self.assertEqual(analyze_presentation('ab',['a','b'],[('a','b','a')])['summary']['active_group_order_exact'],'1')
    def test_balanced_rule_roles(self):
        rules=[('a','b','a'),('b','a','b')];r=analyze_presentation('ab',['a','b'],rules);self.assertEqual(r['active_maps'],brute('ab',['a','b'],rules));self.assertEqual(r['summary']['active_group_order_exact'],'2')
    def test_duplicate_rule_multiplicity(self):
        rules=[('a','b','a'),('a','b','a'),('b','a','b')];self.assertEqual(analyze_presentation('ab',['a','b'],rules)['summary']['active_group_order_exact'],'1')
    def test_inactive_factorial_and_orbit(self):
        r=analyze_presentation('abcde',['a'],[]);self.assertEqual(r['summary']['inactive_factorial'],'24');self.assertEqual(r['summary']['full_presentation_group_order_exact'],'24');self.assertEqual(r['exact_orbits'],[[0],[1,2,3,4]])
    def test_tested_cap(self):
        r=analyze_presentation('abc',['ab','bc','ca'],[],max_tested=1);self.assertEqual(r['summary']['reason'],'TESTED_CAP');self.assertIsNone(r['summary']['active_group_order_exact']);self.assertEqual(r['summary']['full_group_order_lower_bound'],'1');self.assertIsNone(r['exact_orbits'])
    def test_certificate_cap(self):self.assertEqual(analyze_presentation('abc',['ab','bc','ca'],[],max_certificates=1)['summary']['reason'],'CERTIFICATE_CAP')
    def test_zero_time_cap(self):
        r=analyze_presentation('ab',['a','b'],[],seconds_cap=0);self.assertEqual(r['summary']['reason'],'TIME_CAP');self.assertEqual(r['summary']['P1'],'UNRESOLVED')
    def test_zero_test_cap(self):self.assertEqual(analyze_presentation('ab',['a','b'],[],max_tested=0)['summary']['stored_active_certificates'],0)
    def test_input_guards(self):
        for alphabet,words,rules in [('aa',['a'],[]),('ab',['a','a'],[]),('ab',['c'],[]),('ab',['a'],[('a','','c')]),('ab',['a'],[('','','a')])]:
            with self.subTest(alphabet=alphabet,words=words),self.assertRaises(ValueError):analyze_presentation(alphabet,words,rules)
    def test_no_materialized_factorial_pool(self):
        # Ten interchangeable active symbols must stop after one, not prebuild10! pools.
        r=analyze_presentation('abcdefghij',list('abcdefghij'),[],max_tested=1);self.assertEqual(r['summary']['tested_active_candidates'],1);self.assertEqual(r['summary']['active_candidate_bound'],'3628800')
    def test_checkpoint_and_full_brute_cycle(self):
        alphabet='abcdefg';words=[alphabet[i]+alphabet[(i+1)%7] for i in range(7)];journal=[];cert=[];r=analyze_presentation(alphabet,words,[],on_certificate=lambda j,p:cert.append((j,p)),on_checkpoint=lambda t,n:journal.append((t,n)))
        self.assertEqual(r['summary']['active_group_order_exact'],'7');self.assertEqual(sorted(r['active_maps']),brute(alphabet,words,[]));self.assertEqual([j for j,n in journal],[1000,2000,3000,4000,5000]);self.assertEqual(len(cert),7)
    def test_dormant_rule_caution(self):
        # This rule cannot apply to either word. Presentation symmetry can be
        # stricter than symmetry of the actually accepted output language.
        r=analyze_presentation('abc',['a','b'],[('c','','a')]);self.assertEqual(r['summary']['active_group_order_exact'],'1');self.assertFalse(r['summary']['accepted_language_or_finite_key_identifiability_claim'])
