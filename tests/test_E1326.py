import unittest

from tools import E1326 as s


def line(index, locus, text, group='f1', page='f1r', fold=0):
    return dict(source_index=index, locus=locus, line=text, group=group, page=page, fold=fold, K=len(text.split()))


class CrossedWitnessTests(unittest.TestCase):
    def test_match_is_literal_and_counts_unmatched_on_both_sides(self):
        a = [line(1,'L1','a a ab'), line(2,'L2','a a b'), line(3,'L3','a b a')]
        b = [line(8,'L1','b a ab'), line(9,'L2','b a a'), line(10,'L3','a b a',page='f1v')]
        original, observed = s.match(a,b,False)
        independent, replay = s.match(a,b,True)
        self.assertEqual(original,independent)
        self.assertEqual(observed,replay)
        self.assertEqual(observed['support']['agreement'],dict(tail=1,count=2,lengths=2))
        self.assertEqual(observed['shared'][0]['source_indices'],[1,8])
        self.assertEqual([len(observed['unmatched'][v]) for v in s.VIEWS],[1,1])
        self.assertFalse(observed['support']['passes'])

    def test_reject_ambiguous_keys_and_fold_conflicts(self):
        a = line(1,'L1','a a a')
        for audit in (False,True):
            with self.assertRaises(AssertionError):
                s.match([a,a],[],audit)
            with self.assertRaises(AssertionError):
                s.match([a],[dict(a,fold=1)],audit)

    def test_crossed_effects_resolve_observation_fit_and_interaction(self):
        for values, outcome in (((0.,.6,.01,.61),'OBSERVATION_LINKED'),
                                ((0.,.01,.6,.61),'FIT_LINKED'),
                                ((0.,.5,.5,1.),'OBSERVATION_AND_FIT_LINKED'),
                                ((0.,0.,0.,.6),'UNRESOLVED')):
            effect = s.contrast(*values)
            self.assertAlmostEqual(effect['diagonal'],effect['observed']+effect['fitted'])
            self.assertAlmostEqual(effect['interaction'],effect['fit_given_it']-effect['fit_given_zl'])
            groups = [dict(effects=effect) for _ in range(3)]
            production, audit = [s.summarize(groups,flag) for flag in (False,True)]
            s.base.near(production,audit)
            self.assertEqual(s.decide(production['summary']),outcome)

    def test_frozen_group_rate_denominators_remain_distinct(self):
        group = dict(continuation_minus_onset_bits=2., lines=4, glyphs=100)
        self.assertEqual(s.rate(group),.5)
        self.assertEqual(s.rate(group,'glyphs'),.02)


if __name__=='__main__':
    unittest.main()
