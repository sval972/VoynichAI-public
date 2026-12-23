import unittest,math,itertools,json,copy
from fractions import Fraction as F
from src.statistics.continuous_line import ContinuousLine
from src.statistics.eligible_line import FrozenRows,selection,reset_selection,adjusted_score
from src.statistics.eligible_evaluation import summarize,decision
from tools.E1125_selection_oracle import absorbing
from tools.E1124_line_oracle import LineOracle
from tools.E1112_word_oracle import S
from tools.E1124_inputs import partition
from tools.audit_E1125 import summary_oracle,outcome_oracle
from tools.audit_E1124 import close

def exact_solve(a,b):
    a=[list(row)+[v] for row,v in zip(a,b)];n=len(a)
    for j in range(n):
        k=next(k for k in range(j,n) if a[k][j]);a[j],a[k]=a[k],a[j];z=a[j][j];a[j]=[v/z for v in a[j]]
        for i in range(n):
            if i==j:continue
            z=a[i][j];a[i]=[v-z*w for v,w in zip(a[i],a[j])]
    return [r[-1] for r in a]
def exact_event(snapshot):
    o=LineOracle(snapshot);gs=o.glyphs;states=list(itertools.product((S,' ',*gs),gs));ix={s:i for i,s in enumerate(states)};n=len(states)
    a=[[F(int(i==j)) for j in range(n)] for i in range(n)];s=[]
    for i,state in enumerate(states):
        row=o.row(state);s.append(row[' '])
        for u in gs:a[i][ix[state[-1],u]]-=row[u]
    h1=exact_solve(a,s);rhs=[o.row(state)[' ']*sum(o.row((state[-1],' '))[u]*h1[ix[' ',u]] for u in gs) for state in states];h2=exact_solve(a,rhs)
    return sum(o.first[u]*h2[ix[S,u]] for u in gs),states,h1,h2
class SelectionTests(unittest.TestCase):
    def test_dense_and_absorbing_against_exact_rational_event(self):
        for lines in (('ab a','a b a','b'),('aa','b b','b a b a')):
            lm=ContinuousLine([tuple(s) for s in lines],('a','b'));snap=lm.lm.snapshot();exact,states,h1,h2=exact_event(snap);p=selection(snap);o=absorbing(snap)
            self.assertEqual(p['states'],states);self.assertAlmostEqual(p['probability'],float(exact),12)
            self.assertLessEqual(o['lower']-1e-14,float(exact));self.assertGreaterEqual(o['upper']+1e-14,float(exact))
            self.assertLessEqual(o['remaining_active_mass'],1e-13)
            for a,b in zip(p['h1'],h1):self.assertAlmostEqual(a,float(b),12)
            for a,b in zip(p['h2'],h2):self.assertAlmostEqual(a,float(b),12)
    def test_frozen_rows_snapshot_and_causal_space_support(self):
        m=ContinuousLine([tuple(s) for s in ('a b','ab','b a b')],('a','b'));f=FrozenRows(m.lm.snapshot())
        self.assertEqual(f.first,m.first);self.assertEqual(json.loads(json.dumps(f.lm.snapshot())),json.loads(json.dumps(m.lm.snapshot())))
        for context in itertools.product((S,' ','a','b'),repeat=2):
            self.assertEqual(f.row(context),m.row(context));self.assertEqual(sum(f.row(context).values()),1)
    def test_geometric_event_and_conditional_normalization(self):
        for rho in (F(1,5),F(1,2),F(3,4)):
            r=reset_selection(rho);self.assertEqual(F(r['probability_exact']),(1-rho)**2)
            partial=sum(rho*(1-rho)**(k-1) for k in range(3,300));self.assertAlmostEqual(float(partial/F(r['probability_exact'])),1,12)
            self.assertAlmostEqual(r['log2_probability'],math.log2(float((1-rho)**2)),12)
    def test_score_signs_support_and_conservation(self):
        r=dict(log2_probability=-2.);c=dict(log2_probability=-1.);s=adjusted_score(dict(RESET=10.,CONTINUOUS=9.),r,c,3)
        self.assertEqual(s['gains_bits'],dict(full=1.,selection=-1.,conditional=0.))
        with self.assertRaises(ValueError):adjusted_score(dict(RESET=10.,CONTINUOUS=9.),r,c,2)
    def test_paired_group_weighting_and_symmetric_decision(self):
        rows=[dict(group=str(g),fold=g,n_gaps=4+g,score=adjusted_score(dict(RESET=10.,CONTINUOUS=9.),dict(log2_probability=-.5),dict(log2_probability=-.6),3)) for g in range(4) for _ in range(g+1)]
        s=summarize(rows);self.assertEqual(decision([s,s]),'CONT_RETAINS_ELIGIBLE_ADVANTAGE');self.assertLess(s['max_bootstrap_accounting_residual'],1e-12)
        independent=summary_oracle(rows);close(s,independent);self.assertEqual(decision([s,s]),outcome_oracle([independent,independent]))
        reverse=copy.deepcopy(s)
        for c in ('full','selection','conditional'):
            g=reverse['gains'][c];g['equal_group']=-g['equal_group'];g['low'],g['high']=-g['high'],-g['low']
        self.assertEqual(decision([reverse,reverse]),'RESET_ELIGIBLE_ADVANTAGE');self.assertEqual(decision([s,reverse]),'NEITHER_FROZEN_MARGIN')
    def test_original_physical_fold_isolation(self):
        rows=[dict(source_index=i,fold=i%5,group=str(i)) for i in range(10)];fit,target=partition(rows,2)
        self.assertEqual([r['source_index'] for r in target],[2,7]);self.assertFalse({r['source_index'] for r in fit}&{r['source_index'] for r in target})
        rows[0]['group']=rows[2]['group']
        with self.assertRaises(ValueError):partition(rows,2)
if __name__=='__main__':unittest.main()
