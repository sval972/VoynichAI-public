import unittest

from tests import test_E1330 as fixtures
from tools import E1332 as s


class LastSignClassEffectTests(unittest.TestCase):
    def setUp(self):
        owned = fixtures.MatchedEventMassTests()
        owned.setUp()
        rows = owned.rows+[dict(group='f1',line='aba abb baa'),dict(group='f2',line='bba bbb aba')]
        self.snapshot,self.fit = s.common.class_fit(rows,['a','b','q',' '],owned.labels,False)
        self.weights = {c:s.role.role_fit(self.snapshot,p,None) for c,p in self.fit['models'].items()}

    def test_frozen_weights_share_a_last_sign_and_preserve_stopping(self):
        models,last = s.prepare(self.snapshot,self.fit,self.weights,None,False,None)
        audited,_ = s.prepare(self.snapshot,self.fit,self.weights,last,True,None)
        self.assertEqual(last['A']['q']['contexts'],0)
        self.assertEqual(set(last['A']['q']['bias_exact'].values()),{'1'})
        broad = models[s.role.ROLE]['A'][0]
        choice = models[s.CHOICE]['A'][0]
        law = models[s.LAST]['A'][0]
        baseline = models[s.CONTROL]['A'][0]
        corrections = []
        for h in [('a','b'),('b','b')]:
            b,x = broad.row(h),law.row(h)
            self.assertEqual(x,audited[s.LAST]['A'][0].row(h))
            self.assertEqual(sum(x.values()),1)
            self.assertEqual((x[' '],x[s.role.EOS]),(b[' '],b[s.role.EOS]))
            self.assertEqual(baseline.row(h),b)
            corrections.append((x['a']/x['b'])/(b['a']/b['b']))
        self.assertEqual(*corrections)
        for h in [(' ','b'),(s.role.START,'a'),('a',' ')]:
            self.assertEqual(law.row(h),choice.row(h))
            self.assertEqual(baseline.row(h),choice.row(h))
        self.assertEqual(law.row(('a','q')),broad.row(('a','q')))

    def test_outcome_requires_gain_beyond_control_to_claim_sufficiency(self):
        up = dict(mean=.25,low=.1,high=.4)
        near = dict(mean=.01,low=-.1,high=.13)
        packet = dict(choice_minus_last=dict.fromkeys(s.VIEWS,near),last_minus_control=dict.fromkeys(s.VIEWS,near))
        self.assertEqual(s.decide(packet),'UNRESOLVED')
        packet['last_minus_control'] = dict.fromkeys(s.VIEWS,up)
        self.assertEqual(s.decide(packet),'LAST_SIGN_SUFFICIENT_AT_MARGIN')
        packet['choice_minus_last'] = dict.fromkeys(s.VIEWS,up)
        self.assertEqual(s.decide(packet),'FULL_CHOICE_ADVANTAGE')


if __name__=='__main__':
    unittest.main()
