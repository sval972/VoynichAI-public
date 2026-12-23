from fractions import Fraction
import unittest

from tools import E1339 as s


class HistoricalRepeatCalibrationTests(unittest.TestCase):
    def test_repeat_expectation_is_forecast_for_preceding_word(self):
        rows = [dict(group=f'f{f}',fold=f,words=['a','b','b','ab']) for f in range(5)]
        a,ac = s.select(rows,False,lambda:None)
        b,bc = s.select(rows,True,lambda:None)
        s.base.near(ac,bc)
        self.assertEqual(ac['pairs'],15)
        self.assertEqual(ac['equal_length'],10)
        self.assertEqual(ac['observed'],5)
        self.assertEqual(set(a),set(b))
        for k in a:
            s.base.near([list(x) for x in a[k]],[list(x) for x in b[k]])
        models = s.prior.train(rows,False)
        self.assertAlmostEqual(ac['expected'],5*float(s.prior.exact_mass(['a'],'a',models[0])
                                                      +s.prior.exact_mass(['b'],'b',models[0])))

    def test_equal_cell_weights_and_synchronized_draws(self):
        c = {(2,1,0):[('f1',1,.2),('f1',0,.3)],
             (3,1,0):[('f2',0,.1)]*4}
        groups = s.aggregate(c,list(c))
        self.assertEqual([r['weight'] for r in groups.values()],[1.,1.])
        a,b = [s.paired(dict.fromkeys(s.reuse.VIEWS,groups),7,audit) for audit in (False,True)]
        s.base.near(a,b)
        self.assertEqual(a['draws'][s.reuse.VIEWS[0]],a['draws'][s.reuse.VIEWS[1]])
        self.assertAlmostEqual(a['summaries'][s.reuse.VIEWS[0]]['mean'],float(Fraction(3,40)))

    def test_deficit_decision_checks_both_controls(self):
        up = dict(mean=.025,low=.01,high=.04)
        near = dict(mean=.003,low=-.003,high=.008)
        data = dict.fromkeys(s.VIEWS,up)
        self.assertEqual(s.decide(data),'REPEAT_SHORTFALL_PRESENT_IN_KNOWN_WRITING')
        data.update(dict.fromkeys(s.historical.FORMS,near))
        self.assertEqual(s.decide(data),'HISTORICAL_SHORTFALL_WITHIN_ZERO_MARGIN')


if __name__=='__main__':
    unittest.main()
