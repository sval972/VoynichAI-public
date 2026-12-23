import unittest
from fractions import Fraction as F
from src.statistics.wildcard_abbreviation_channel import LengthOnlyAbbreviationChannel as C,FiniteLexiconInverse as I,WildcardInverseLimit

class WildcardChannelTests(unittest.TestCase):
    def test_all_actions_normalized(self):
        c=C(['x','xy'],2);mask,choices=c.choices('aa',0,[0]*4);self.assertEqual(mask,(0,1,2,3));self.assertAlmostEqual(sum(p for k,a,b,p in choices),1)
    def test_remaining_length_changes_availability(self):
        mask,choices=C(['x','xy'],2).choices('aa',1,[0]*4);self.assertEqual(mask,(0,2));self.assertEqual(len(choices),3)
    def test_full_word_wildcard_probability(self):self.assertAlmostEqual(C(['x','xy'],2).word_statistics('x','aa',[0]*4)['probability'],.2)
    def test_equal_spelling_blind_probability(self):
        c=C(['x','xy'],2);self.assertEqual(c.word_statistics('x','aa',[0]*4)['probability'],c.word_statistics('x','ab',[0]*4)['probability'])
    def test_multiple_length_paths_added(self):
        s=C(['x','xy'],2).word_statistics('xx','aaa',[0]*4);self.assertAlmostEqual(s['probability'],float(F(8,75)))
        for a,b in zip(s['chosen'],[1.,1.,0.,0.]):self.assertAlmostEqual(a,b)
        self.assertAlmostEqual(s['mask_counts'][(0,1,2,3)],float(F(11,8)));self.assertAlmostEqual(s['mask_counts'][(0,2)],float(F(5,8)))
    def test_mark_equal_to_literal(self):
        s=C(['a'],2).word_statistics('a','a',[0,0]);self.assertEqual(s['probability'],1.);self.assertEqual(s['chosen'],[.5,0.])
    def test_composite_overlap_paths_added(self):self.assertAlmostEqual(C(['x','xx'],2).word_statistics('xx','aa',[0]*4)['probability'],float(F(4,15)))
    def test_empty_identity(self):self.assertEqual(C(['x'],2).word_statistics('','',[0,0])['probability'],1)
    def test_no_zero_length_mark(self):self.assertEqual(C(['x'],2).word_statistics('x','',[0,0])['probability'],0)
    def test_unsupported_literal(self):self.assertEqual(C(['x'],2).word_statistics('c','a',[0,0])['probability'],0)
    def test_duplicate_units_rejected(self):
        with self.assertRaises(ValueError):C(['x','x'])
    def test_empty_units_rejected(self):
        with self.assertRaises(ValueError):C([])
    def test_empty_marker_rejected(self):
        with self.assertRaises(ValueError):C([''])
    def test_zero_bound_rejected(self):
        with self.assertRaises(ValueError):C(['x'],0)
    def test_boolean_bound_rejected(self):
        with self.assertRaises(ValueError):C(['x'],True)
    def test_trie_all_length_two_words(self):self.assertEqual(I(['aa','ab','ba','bb'],['x'],2).candidates('x')[0],('aa','ab','ba','bb'))
    def test_trie_keeps_literal_anchor(self):self.assertEqual(I(['aa','ab','ba','bb'],['x'],1).candidates('ax')[0],('aa','ab'))
    def test_trie_empty_original(self):self.assertEqual(I(['','a'],['x'],1).candidates('')[0],('',))
    def test_trie_no_support(self):self.assertEqual(I(['a'],['x'],1).candidates('c')[0],())
    def test_trie_duplicate_words_rejected(self):
        with self.assertRaises(ValueError):I(['a','a'],['x'])
    def test_trie_state_cap_not_zero(self):
        with self.assertRaises(WildcardInverseLimit):I(['a','b'],['x'],1,max_states=1).candidates('x')
    def test_trie_candidate_cap_not_zero(self):
        with self.assertRaises(WildcardInverseLimit):I(['a','b'],['x'],1,max_candidates=1).candidates('x')
    def test_likelihood_posterior_not_arbitrary_choice(self):
        p=C(['x'],2).observation_statistics('x',[(w,F(1,4)) for w in ['aa','ab','ba','bb']],[0,0]);self.assertEqual(p['posterior'],{w:.25 for w in ['aa','ab','ba','bb']})
    def test_invalid_negative_resource_cap(self):
        with self.assertRaises(ValueError):I(['a'],['x'],1,max_states=-1)

if __name__=='__main__':unittest.main()
