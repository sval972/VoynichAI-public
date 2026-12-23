import unittest,itertools,math,json,inspect,copy
from fractions import Fraction as F
from src.statistics.continuous_line import ContinuousLine,render,validate_line,SPACE
from src.statistics.count_free_gaps import score_state
from src.statistics.productive_q_words import START,EOS
from src.statistics.full_line_evaluation import line_score,summarize,decision
from tools.E1124_line_oracle import LineOracle
from tools.E1124_inputs import partition
from tools.audit_E1112 import prior_snapshot
from tools.audit_E1124 import summary_independently,outcome_independently,close

def masks(n):
    for flags in itertools.product((0,1),repeat=n):yield tuple(i for i,b in enumerate(flags,1) if b)
def model():return ContinuousLine([tuple('ab a'),tuple('b ab'),tuple('aaa'),tuple('b b')],tuple('ab'))
class ContinuousTests(unittest.TestCase):
    def test_render_is_reversible_and_invalid_lines_refused(self):
        for cuts in masks(4):
            line=render('ababa',cuts);self.assertEqual(tuple(u for u in line if u!=SPACE),tuple('ababa'))
            position=0;actual=[]
            for u in line:
                if u==SPACE:actual.append(position)
                else:position+=1
            self.assertEqual(tuple(actual),cuts)
        for invalid in ('',' a','a ','a  b','ac'):
            with self.assertRaises(ValueError):model().log_probability(tuple(invalid))
        for cuts in ((0,),(2,),(1,1),(1,0)):
            with self.assertRaises(ValueError):render('ab',cuts)
        with self.assertRaises(ValueError):model().predict_mask('ac')
    def test_independent_counts_rows_normalized_and_stopping_bound(self):
        m=model();snap=prior_snapshot([(tuple(s),'LINE') for s in ('ab a','b ab','aaa','b b')],('a','b',' '),' ')['lm']
        self.assertEqual(json.loads(json.dumps(m.lm.snapshot())),snap);o=LineOracle(snap)
        self.assertEqual(m.first,o.first);self.assertEqual(sum(m.first.values()),1);self.assertNotIn(SPACE,m.first)
        lower=m.lm.stopping_lower_bound();self.assertGreater(lower,0)
        for a in (START,'a','b',SPACE):
            for b in ('a','b',SPACE):
                row=m.row((a,b));self.assertEqual(row,o.row((a,b)));self.assertEqual(sum(row.values()),1);self.assertGreater(min(row.values()),0)
                if b==SPACE:self.assertEqual(set(row),{'a','b'})
                else:self.assertGreaterEqual(row[EOS],lower)
    def test_all_tiny_renderings_exact_joint_partition_marginals(self):
        m=model();o=LineOracle(m.lm.snapshot())
        for n in range(1,6):
            for glyphs in itertools.product('ab',repeat=n):
                p=m.predict_mask(glyphs);ind=o.predict(glyphs);laws={cuts:o.exact_probability(render(glyphs,cuts)) for cuts in masks(n-1)};z=sum(laws.values())
                self.assertLessEqual(z,1);self.assertAlmostEqual(p['log_partition'],math.log(float(z)),11);self.assertAlmostEqual(ind['log_partition'],p['log_partition'],11)
                for i,mu in enumerate(p['marginals'],1):
                    exact=sum(v for cuts,v in laws.items() if i in cuts)/z
                    self.assertAlmostEqual(mu,float(exact),11);self.assertAlmostEqual(ind['marginals'][i-1],mu,11)
                for cuts,value in laws.items():
                    line=render(glyphs,cuts);s=score_state(p,cuts)
                    self.assertAlmostEqual(s['log_numerator'],math.log(float(value)),11);self.assertAlmostEqual(m.log_probability(line),s['log_numerator'],11)
                    self.assertAlmostEqual(s['log_probability'],math.log(float(value/z)),11)
                expected=sum((len(cuts)+1)*v for cuts,v in laws.items())/z;self.assertAlmostEqual(p['expected_words'],float(expected),11)
    def test_primary_prefix_score_and_no_conditional_target_arguments(self):
        m=model();line=tuple('ab ab');o=LineOracle(m.lm.snapshot());self.assertAlmostEqual(m.log_probability(line),o.full_log_probability(line),13)
        self.assertEqual(list(inspect.signature(m.log_probability).parameters),['line']);self.assertEqual(list(inspect.signature(m.predict_mask).parameters),['stream'])
        before=copy.deepcopy(m.snapshot());m.predict_mask('abab');self.assertEqual(before,m.snapshot())
    def test_physical_fold_isolation(self):
        rows=[dict(group=f'g{i}',source_index=i,fold=i%5) for i in range(10)];fit,target=partition(rows,0)
        self.assertEqual({r['source_index'] for r in target},{0,5});self.assertFalse({r['group'] for r in fit}&{r['group'] for r in target})
        bad=copy.deepcopy(rows);bad[1]['group']=bad[0]['group']
        with self.assertRaises(ValueError):partition(bad,0)
    def test_symmetric_joint_decision_and_tradeoffs(self):
        def summary(d):return dict(gains=dict(full=dict(equal_group=d*.02,low=d*.02-.001,high=d*.02+.001),mask=dict(equal_group=d*.003)),calibration=dict(RESET=dict(count_mse=2+d*.1),CONTINUOUS=dict(count_mse=2)))
        for d,name in ((1,'CONTINUOUS_JOINT_ADVANTAGE'),(-1,'RESET_JOINT_ADVANTAGE')):
            s=summary(d);self.assertEqual(decision([s,s]),name)
            for target in ('mask','count','full'):
                q=copy.deepcopy(s)
                if target=='mask':q['gains']['mask']['equal_group']*=-1
                if target=='count':q['calibration']['RESET']['count_mse']=2-d*.1
                if target=='full':q['gains']['full']['equal_group']=d*.009
                self.assertEqual(decision([s,q]),'NO_JOINT_WINNER')
        self.assertEqual(decision([summary(1),summary(-1)]),'NO_JOINT_WINNER')
    def test_group_weighting_and_all_paired_component_accounting(self):
        rows=[]
        for g in range(3):
            for j in range(g+1):
                reset=dict(log_numerator=-10.,log_probability=-3.,brier_sum=.4,expected_words=3.,actual_words=3,count_squared_error=0.,count_bias=0.)
                continuous=dict(reset,log_numerator=-9.,log_probability=-2.)
                score=line_score(reset,dict(log_partition=-7.),continuous)
                rows.append(dict(group=str(g),fold=g,n_gaps=3+g,score=score))
        s=summarize(rows);self.assertEqual(s['lines'],6);self.assertAlmostEqual(s['gains']['full']['equal_group'],s['gains']['glyph']['equal_group']+s['gains']['mask']['equal_group'],13)
        other=summary_independently(rows);close(s,other);self.assertEqual(decision([s,s]),outcome_independently([other,other]))
        self.assertLessEqual(s['max_bootstrap_accounting_residual'],1e-12)
        expected=sum(1/math.log(2)/(4+g) for g in range(3))/3;self.assertAlmostEqual(s['gains']['full']['equal_group'],expected,13)
if __name__=='__main__':unittest.main()
