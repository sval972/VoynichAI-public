import math
import unittest
from itertools import product

from src.statistics.continuous_line import ContinuousLine
from tools import E1325 as s


class ProfilePlacementTests(unittest.TestCase):
    def setUp(self):
        glyphs = tuple('ab')
        a = ['a ab aa', 'ab a aa', 'ba ab a']
        b = ['b bb bb', 'ba b bb', 'ab ba b']
        self.profile = ContinuousLine(a,glyphs).lm.snapshot()
        self.snapshot = ContinuousLine(a+b,glyphs).lm.snapshot()
        self.fitted = s.role.role_fit(self.snapshot,self.profile,None)

    def hybrids(self, audit):
        rows = s.role.LineOracle if audit else s.role.FrozenRows
        full = rows(self.profile)
        broad = s.role.RoleRows(rows(self.snapshot),self.fitted)
        for a,b in ((full,broad),(broad,full)):
            hybrid = s.HybridRows(a,b)
            s.check_placement(hybrid,a,b)
            yield hybrid

    def test_independent_rows_change_both_role_sets(self):
        left, right = self.hybrids(False)
        self.assertNotEqual(left.first,right.first)
        self.assertNotEqual(left.row(('a',' ')),right.row(('a',' ')))
        self.assertNotEqual(left.row((' ','a')),right.row((' ','a')))
        self.assertNotEqual(left.row(('a','b')),right.row(('a','b')))
        self.assertIn(s.role.EOS,left.row(('a','b')))
        self.assertIn(' ',right.row(('a','b')))

    def test_both_hybrid_paths_normalize_at_exact_lengths(self):
        original = s.original.previous
        paths = list(zip(self.hybrids(False),self.hybrids(True),strict=True))
        for law, audit_law in paths:
            forward = s.role.sampler(law)
            k = s.role.spelling.kernel(forward)
            backward, q = s.role.audit_engine(audit_law,None)
            s.base.near(k,q)
            tails = [''.join(head)+' '+end for head in product('ab',repeat=2) for end in 'ab']
            values = [s.role.spelling.score(law,k,x,3)['conditional_tail_log_probability'] for x in tails]
            exact = math.log(math.fsum(math.exp(v) for v in values))
            row = dict(tail=tails[0],K=3,observed_glyphs=3)
            for active in (False,True):
                model = (audit_law,backward,q) if active else (law,forward,k)
                _, probability, shape = original.score_line(row,{'A':model},active)
                self.assertAlmostEqual(probability['A'],values[0],places=12)
                self.assertAlmostEqual(shape['A'],exact,places=12)

    def test_primary_rule_distinguishes_direction_and_equivalence(self):
        name = 'onset_minus_continuation'
        for (mean,low,high),outcome in (
            ((.01,.006,.02),'DETAILED_ONSET_ADVANTAGE'),
            ((-.01,-.02,-.006),'DETAILED_CONTINUATION_ADVANTAGE'),
            ((.001,-.002,.004),'WITHIN_ONSET_CONTINUATION_MARGIN'),
            ((.01,-.003,.02),'UNRESOLVED'),
        ):
            record = {name:{'conditional':dict(mean=mean,low=low,high=high)}}
            self.assertEqual(s.decide(dict.fromkeys(s.base.VIEWS,record)),outcome)


if __name__=='__main__':
    unittest.main()
