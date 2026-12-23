import unittest
from fractions import Fraction as F
from math import log
from src.statistics.sparse_rule_expansion_counts import SparseExpansionCounter
from src.statistics.sparse_spelling_rule_channel import SparseSpellingRuleChannel
from tools.E288_exact_spelling_reference import enumerate_spellings
class ExpansionTests(unittest.TestCase):
    def counter(self):return SparseExpansionCounter(('a','aa'),2,(('a','a'),('ba','aa')),[log(1/3),log(4)],F(1,1000))
    def test_rule_background_and_literal_collisions(self):
        word='aba';raw='aaa';q,c,r,b=enumerate_spellings(word,('a','aa'),2,(('a','a'),('ba','aa')),F(1,1000),(F(1,3),F(4)))[0][raw];s=self.counter().statistics(raw,word)
        self.assertAlmostEqual(s['probability'],float(q),places=12)
        for key,n in c.items():self.assertAlmostEqual(s['spelling_counts'][key],float(n/q),places=12)
    def test_split_conserves_total(self):
        s=self.counter().statistics('aaa','aba')
        for key,n in s['spelling_counts'].items():self.assertAlmostEqual(n,s['rule_spelling_counts'].get(key,0)+s['background_spelling_counts'].get(key,0),places=14)
    def test_empty_identity(self):self.assertEqual(self.counter().statistics('','')['probability'],1)
    def test_impossible_word(self):self.assertEqual(self.counter().statistics('z','aba')['probability'],0)
    def test_no_rules_has_no_rule_mass(self):self.assertFalse(SparseExpansionCounter(('x',),2,(),[],F(1,1000)).statistics('x','ab')['rule_spelling_counts'])
    def test_rule_removal_keeps_background_support(self):self.assertGreater(SparseExpansionCounter(('x',),2,(),[],F(1,1000)).statistics('x','ab')['probability'],0)
    def test_probability_agrees_with_qualified_kernel(self):
        self.assertAlmostEqual(self.counter().statistics('aaa','aba')['probability'],self.counter().channel.word_statistics('aaa','aba',[log(1/3),log(4)])['probability'],places=14)
    def test_same_likelihood_signature_different_spellings(self):
        c=SparseExpansionCounter(('x',),2,(),[],F(1,1000));a=c.statistics('x','aa');b=c.statistics('x','bb');self.assertEqual(c.channel.signature('x','aa'),c.channel.signature('x','bb'));self.assertEqual(a['probability'],b['probability']);self.assertNotEqual(a['spelling_counts'],b['spelling_counts'])
    def test_unicode_spelling(self):self.assertEqual(set(SparseExpansionCounter(('ü',),2,(('אב','ü'),),[0],F(1,1000)).statistics('ü','אב')['spelling_counts']),{('ü','אב')})
    def test_underflow_distinct_from_impossibility(self):
        with self.assertRaises(FloatingPointError):SparseExpansionCounter(('x',),2,(('a','x'),),[40],F(1,1000)).statistics('a'*30,'a'*30)
    def test_invalid_weights(self):
        with self.assertRaises(ValueError):SparseExpansionCounter(('x',),2,(('a','x'),),[],F(1,1000))
    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):self.counter().statistics(1,'a')
if __name__=='__main__':unittest.main()
