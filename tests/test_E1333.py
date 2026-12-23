from fractions import Fraction
import unittest

import numpy as np

from tests import test_E1332 as owned
from tools import E1333 as s


class SeparateSignClassEffectTests(unittest.TestCase):
    def test_matches_known_additive_tables_and_sets_component_gauge(self):
        glyphs = tuple('abq')
        contexts = [('a','a'),('a','b'),('b','a'),('b','b'),('q','q')]
        bases = np.array([[.2,.3,.5],[.3,.2,.5],[.4,.2,.4],[.5,.3,.2],[.2,.5,.3]])
        left = dict(a=[1,1,1],b=[.5,2,1],q=[3,.5,1])
        right = dict(a=[3,.4,1],b=[.8,2,1],q=[.5,2,1])
        targets = np.array([p*np.array(left[a])*np.array(right[b])
                            for p,(a,b) in zip(bases,contexts,strict=True)])
        targets *= (100/targets.sum(axis=1))[:,None]
        result = s.proportional(bases,targets,contexts,glyphs,None)
        l,r = [{b:[float(Fraction(v[u])) for u in glyphs] for b,v in rows.items()}
               for rows in result['vectors']]
        self.assertEqual(l['a'],[1,1,1])
        self.assertEqual(l['q'],[1,1,1])
        for h,p,y in zip(contexts,bases,targets,strict=True):
            x = p*np.array(l[h[0]])*np.array(r[h[1]])
            np.testing.assert_allclose(100*x/x.sum(),y,atol=1e-8,rtol=0)

    def test_fits_keep_stopping_and_audit_crossed_context_scores(self):
        fixture = owned.LastSignClassEffectTests()
        fixture.setUp()
        snap,fit,role_weights = fixture.snapshot,fixture.fit,fixture.weights
        last = {c:s.previous.fit_last(snap,p,s.role.RoleRows(s.role.FrozenRows(snap),role_weights[c]),None)
                for c,p in fit['models'].items()}
        models,weights = s.prepare(snap,fit,role_weights,last,None,False,None)
        ref,_ = s.prepare(snap,fit,role_weights,last,weights,True,None)
        for c in s.original.CLASSES:
            law = models[s.ADD][c][0]
            for h in [('a','b'),('b','a'),('a','q'),(' ','b'),('a',' ')]:
                self.assertEqual(law.row(h),ref[s.ADD][c][0].row(h))
                self.assertEqual(sum(law.row(h).values()),1)
                for u in (' ',s.role.EOS):
                    self.assertEqual(law.row(h).get(u),law.broad.row(h).get(u))

    def test_decision_requires_equivalence_and_gain_to_call_sufficiency(self):
        up = dict(mean=.25,low=.1,high=.4)
        eq = dict(mean=.01,low=-.1,high=.13)
        p = dict(choice_minus_additive=dict.fromkeys(s.VIEWS,eq),additive_minus_control=dict.fromkeys(s.VIEWS,eq))
        self.assertEqual(s.decide(p),'UNRESOLVED')
        p['additive_minus_control'] = dict.fromkeys(s.VIEWS,up)
        self.assertEqual(s.decide(p),'ADDITIVE_SUFFICIENT_AT_MARGIN')
        p['choice_minus_additive'] = dict.fromkeys(s.VIEWS,up)
        self.assertEqual(s.decide(p),'FULL_PAIR_ADVANTAGE')


if __name__=='__main__':
    unittest.main()
