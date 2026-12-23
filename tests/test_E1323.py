import math
import unittest
from itertools import product

from src.statistics.continuous_line import ContinuousLine
from tools import E1323 as s


class BoundaryRoleTests(unittest.TestCase):
    def setUp(self):
        a = ['a ab aa', 'ab a aa', 'ba ab a']
        b = ['b bb bb', 'ba b bb', 'ab ba b']
        self.global_snapshot = ContinuousLine(a+b, tuple('ab')).lm.snapshot()
        self.profile = ContinuousLine(a, tuple('ab')).lm.snapshot()

    def test_roles_separate_first_and_second_from_interior(self):
        states = [(s.START,s.START), ('a',' '), (s.START,'b'), (' ','b'), ('a','b')]
        self.assertEqual([s.role(h) for h in states],
                         ['LINE_FIRST','POST_SPACE','WORD_SECOND','WORD_SECOND','WORD_INTERIOR'])

    def test_fitted_rows_preserve_relative_odds_change_within_role(self):
        f = s.role_fit(self.global_snapshot, self.profile, None)
        p = s.RoleRows(s.FrozenRows(self.global_snapshot), f)
        a = s.RoleRows(s.LineOracle(self.global_snapshot), f)
        s.audit_fit(self.global_snapshot, self.profile, a, f)
        corrections = []
        for context in [('a',' '), ('b',' '), ('a','b'), ('b','a')]:
            old, new = p.base.row(context), p.row(context)
            self.assertEqual(new, a.row(context))
            self.assertEqual(sum(new.values()), 1)
            corrections.append(new['a']*old['b']/(new['b']*old['a']))
        self.assertEqual(corrections[0], corrections[1])
        self.assertEqual(corrections[2], corrections[3])
        self.assertNotEqual(corrections[0], corrections[2])
        self.assertEqual(f['POST_SPACE']['bias_exact'][s.EOS], '1')

    def test_exact_length_pushforward_agrees_with_enumerated_spellings(self):
        f = s.role_fit(self.global_snapshot, self.profile, None)
        p = s.RoleRows(s.FrozenRows(self.global_snapshot), f)
        a = s.RoleRows(s.LineOracle(self.global_snapshot), f)
        forward = s.sampler(p)
        k = s.spelling.kernel(forward)
        backward, oracle_kernel = s.audit_engine(a, None)
        s.base.near(k, oracle_kernel)
        tails = [''.join(head)+' '+end for head in product('ab',repeat=2) for end in 'ab']
        total = math.log(math.fsum(math.exp(s.spelling.score(p,k,x,3)['conditional_tail_log_probability'])
                                   for x in tails))
        original = s.prior.previous
        row = dict(K=3, tail='ab b', observed_glyphs=3)
        for engine, kernel, law, audit in ((forward,k,p,False),(backward,oracle_kernel,a,True)):
            _, values, shapes = original.score_line(row, {'A':(law,engine,kernel)}, audit)
            self.assertAlmostEqual(shapes['A'], total, places=12)
            self.assertLess(values['A'], total)

    def test_mirrored_and_equivalence_decisions(self):
        def summary(main, secondary):
            return {name:{'conditional':dict(mean=x[0],low=x[1],high=x[2])}
                    for name,x in [('full_minus_role',main),('role_minus_emission',secondary)]}
        positive, negative = (.02,.01,.03), (-.02,-.03,-.01)
        inside = (.001,-.003,.004)
        for first,second,outcome in (
            (positive,positive,'FULL_ADVANTAGE_BEYOND_BOUNDARY_ROLES'),
            (negative,positive,'BOUNDARY_ROLE_ADVANTAGE_OVER_FULL'),
            (inside,positive,'BOUNDARY_ROLE_SUFFICIENT_AT_MARGIN'),
            (inside,negative,'UNRESOLVED'),
        ):
            self.assertEqual(s.decide(dict.fromkeys(s.base.VIEWS, summary(first,second))), outcome)


if __name__ == '__main__':
    unittest.main()
