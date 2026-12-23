"""Prospective scientific fixtures; execute only after qualification registration."""
import unittest
from fractions import Fraction as F
from itertools import product
from src.statistics.reverse_open_spelling_evidence import (
    ReverseOpenSpellingEvidence, ReversedSpellingAutomaton, ReverseEvidenceResourceLimit)
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from tools.E295_forward_reference import evidence, source_tables, source_probability


class ConstantSource:
    order = 2
    alphabet = ('a','b')
    def next_probability(self,context,char):
        return F(1,2) if char is None else F(1,4)


class SingleSource:
    order = 2
    alphabet = ('a',)
    def next_probability(self,context,char):
        return F(1,2)


class ReverseEvidenceTests(unittest.TestCase):
    def test_empty_boundary(self):
        d = ReverseOpenSpellingEvidence(ConstantSource(),('x',),2)
        r = d.analyze('')
        self.assertEqual(r['evidence'],F(1,2))
        self.assertEqual(r['length_posterior'],{0:F(1)})
        self.assertEqual(r['context_counts'],{})
        self.assertEqual(r['chosen_literals'],0)

    def test_short_boundaries_no_marker(self):
        d = ReverseOpenSpellingEvidence(ConstantSource(),(),3)
        for word,expected in [('a',F(1,8)),('ab',F(1,32)),('aba',F(1,128))]:
            r = d.analyze(word)
            self.assertEqual(r['evidence'],expected)
            self.assertEqual(r['length_posterior'],{len(word):F(1)})
            self.assertEqual(r['chosen_literals'],len(word))

    def test_literal_background_collision(self):
        d = ReverseOpenSpellingEvidence(SingleSource(),('a',),1,background=F(1))
        r = d.analyze('a')
        self.assertEqual(r['evidence'],F(1,4))
        self.assertEqual(r['chosen_background'],(F(1,2),))
        self.assertEqual(r['chosen_literals'],F(1,2))
        self.assertEqual(r['context_counts'],{(1,()):F(1)})

    def test_three_way_collision(self):
        d = ReverseOpenSpellingEvidence(SingleSource(),('a',),1,(('a','a'),),(F(2),),F(1))
        r = d.analyze('a')
        self.assertEqual(r['evidence'],F(1,4))
        self.assertEqual(r['chosen_rules'],(F(1,2),))
        self.assertEqual(r['chosen_background'],(F(1,4),))
        self.assertEqual(r['chosen_literals'],F(1,4))

    def test_failure_link_outputs(self):
        spellings = ('a','ab','aba','ba','aa')
        automaton = ReversedSpellingAutomaton(spellings)
        for n in range(7):
            for chars in product('ab',repeat=n):
                word = ''.join(chars); node = 0
                for c in reversed(word):
                    node = automaton.transition(node,c)
                expected = tuple(i for i,s in enumerate(spellings) if word.startswith(s))
                self.assertEqual(automaton.outputs[node],expected)

    def test_all_nonmatching_rules_still_normalize(self):
        d = ReverseOpenSpellingEvidence(SingleSource(),('x','y'),1,(('a','y'),),(F(3),),F(1))
        # Original must be 'a'; unmatched y rule still appears in its denominator.
        self.assertEqual(d.analyze('a')['evidence'],F(1,24))

    def test_nonuniform_source_factors(self):
        counts = {'a':7,'b':2,'ab':4,'ba':1,'aab':3}
        source = UnicodeEOSWordSource(counts)
        alphabet,table = source_tables(counts,F(1,10))
        d = ReverseOpenSpellingEvidence(source,(),2)
        for n in range(6):
            for chars in product(alphabet,repeat=n):
                word = ''.join(chars)
                self.assertEqual(d.analyze(word)['evidence'],source_probability(word,table))

    def test_unicode_characters_and_composite_emission(self):
        counts = {'α':2,'ב':3,'αב':4}
        case = dict(units=('§','§§'),bound=2,rules=(('αב','§§'),('α','§')),background=F(1,5),weights=(F(2),F(3)))
        d = ReverseOpenSpellingEvidence(UnicodeEOSWordSource(counts),case['units'],case['bound'],case['rules'],case['weights'],case['background'])
        actual = d.analyze('§§'); expected = evidence('§§',counts,F(1,10),case)
        for key in ['evidence','length_posterior','chosen_rules','chosen_background','chosen_literals','context_counts']:
            self.assertEqual(actual[key],expected[key])

    def test_moment_switch_preserves_evidence(self):
        d = ReverseOpenSpellingEvidence(ConstantSource(),('x','xx'),2,(('aa','x'),),(F(2),))
        a = d.analyze('xx'); b = d.analyze('xx',False)
        for key in ['evidence','length_posterior','action_states','growth_states','supported']:
            self.assertEqual(a[key],b[key])
        self.assertNotIn('chosen_rules',b)

    def test_zero_support_is_complete(self):
        d = ReverseOpenSpellingEvidence(ConstantSource(),('x',),2)
        r = d.analyze('z')
        self.assertEqual(r['evidence'],0)
        self.assertFalse(r['supported']); self.assertTrue(r['complete'])
        self.assertEqual(r['context_counts'],{})

    def test_action_resource_cap(self):
        d = ReverseOpenSpellingEvidence(ConstantSource(),('x',),2,max_states=1)
        with self.assertRaises(ReverseEvidenceResourceLimit):
            d.analyze('x')

    def test_growth_resource_cap(self):
        d = ReverseOpenSpellingEvidence(ConstantSource(),('x',),2,max_growth_states=1)
        with self.assertRaises(ReverseEvidenceResourceLimit):
            d.analyze('x')

    def test_bad_model_inputs(self):
        invalid = [dict(bound=0),dict(bound=True),dict(units=('',)),dict(units=('x','x')),
                   dict(rules=(('aaa','x'),)),dict(rules=(('a','q'),)),
                   dict(rules=(('c','x'),)),dict(rules=(('a','x'),('a','x'))),
                   dict(rules=(('a','x'),),weights=(F(),)),dict(background=F()),
                   dict(background=.001),dict(max_states=0),dict(max_growth_states=False)]
        for update in invalid:
            args = dict(source=ConstantSource(),units=('x',),bound=2); args.update(update)
            with self.subTest(update=update),self.assertRaises(ValueError):
                ReverseOpenSpellingEvidence(**args)

    def test_positive_normalized_source_required(self):
        class Bad(ConstantSource):
            def next_probability(self,context,char):
                return F(1,2)
        class NoEOS(ConstantSource):
            def next_probability(self,context,char):
                return F() if char is None else F(1,2)
        for source in [Bad(),NoEOS()]:
            with self.assertRaises(ValueError):
                ReverseOpenSpellingEvidence(source,('x',),2)

    def test_action_count_and_consumed_length_conservation(self):
        d = ReverseOpenSpellingEvidence(ConstantSource(),('x','xx'),2,(('aa','x'),('ab','xx')),(F(2),F(3)))
        r = d.analyze('xx')
        actions = sum(r['chosen_rules'])+sum(r['chosen_background'])+r['chosen_literals']
        self.assertEqual(actions,sum(r['context_counts'].values()))
        consumed = r['chosen_literals']+sum(len(s)*n for (s,u),n in zip(d.rules,r['chosen_rules']))
        consumed += sum((index%d.bound+1)*n for index,n in enumerate(r['chosen_background']))
        self.assertEqual(consumed,sum(length*p for length,p in r['length_posterior'].items()))

    def test_no_word_mode_claim(self):
        r = ReverseOpenSpellingEvidence(ConstantSource(),('x',),2).analyze('x')
        self.assertTrue(r['no_word_mode'])
        self.assertNotIn('mode',r)


if __name__=='__main__':
    unittest.main()
