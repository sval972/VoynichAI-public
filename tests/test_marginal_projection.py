import unittest,itertools,math,inspect,copy
from fractions import Fraction as F
import numpy as np
from src.statistics.marginal_projection import project,score,all_count_logs
from src.statistics.projection_evaluation import summarize
from tools.E1123_projection_oracle import independent_projection,independent_score

def masks(n):
    for k in range(n+1):yield from itertools.combinations(range(1,n+1),k)
def teacher(matrices):
    n=len(matrices);raw={}
    for cuts in masks(n):
        p=F(1);previous=1
        for i,m in enumerate(matrices,1):b=int(i in cuts);p*=m[previous][b];previous=b
        raw[cuts]=p
    z=sum(raw.values());ps={cuts:p/z for cuts,p in raw.items()};mu=[sum(p for cuts,p in ps.items() if i in cuts) for i in range(1,n+1)]
    prediction=dict(initial_log_factor=0.,potentials=[[[math.log(float(v)) for v in r] for r in m] for m in matrices],terminal_logs=[0.,0.],log_partition=math.log(float(z)),
        marginals=list(map(float,mu)),expected_words=float(1+sum(mu)),all_masks=True,fixed_initial_state=1,held_count_input=False)
    return prediction,ps,mu
def probabilities(mu):
    result={}
    for cuts in masks(len(mu)):
        p=F(1)
        for i,m in enumerate(mu,1):p*=m if i in cuts else 1-m
        result[cuts]=p
    return result
def baseline(ps,mu,cuts):
    count=sum(p for c,p in ps.items() if len(c)==len(cuts));p=ps[cuts]
    return math.log(float(p)),math.log(float(p/count)),sum((float(m)-int(i in cuts))**2 for i,m in enumerate(mu,1))

class ProjectionTests(unittest.TestCase):
    def test_all_small_mask_marginals_counts_and_decomposition(self):
        for n in range(7):
            matrices=[[[F(3+i,5+i),F(2,5+i)],[F(1,4+i),F(3+i,4+i)]] for i in range(n)]
            original,ps,mu=teacher(matrices);projection=project(original);oracle=independent_projection(original);pi=probabilities(mu)
            self.assertAlmostEqual(sum(pi.values()),1,14)
            for i,(a,b) in enumerate(zip(projection['marginals'],oracle['marginals'])):self.assertAlmostEqual(a,float(mu[i]),12);self.assertAlmostEqual(a,b,12)
            counts=[sum(p for c,p in pi.items() if len(c)==k) for k in range(n+1)]
            np.testing.assert_allclose(projection['count_log_probabilities'],[math.log(float(p)) for p in counts],atol=1e-12,rtol=0)
            np.testing.assert_allclose(projection['count_log_probabilities'],oracle['count_logs'],atol=1e-12,rtol=0)
            for cuts in ps:
                total,placement,brier=baseline(ps,mu,cuts);a=score(projection,cuts,total,placement,brier);b=independent_score(oracle,cuts,total,placement,brier)
                self.assertAlmostEqual(a['log_probabilities']['PRODUCT']['total'],math.log(float(pi[cuts])),12)
                self.assertAlmostEqual(a['log_probabilities']['PRODUCT']['placement'],math.log(float(pi[cuts]/counts[len(cuts)])),12)
                self.assertAlmostEqual(a['gains_bits']['total'],a['gains_bits']['placement']+a['gains_bits']['count'],12)
                for component in ('total','placement','count'):self.assertAlmostEqual(a['gains_bits'][component],b['gains_bits'][component],12)
    def test_independent_teacher_identity(self):
        rows=[(F(1,5),F(4,5)),(F(2,3),F(1,3)),(F(3,7),F(4,7)),(F(1,2),F(1,2))]
        original,ps,mu=teacher([[list(r),list(r)] for r in rows]);projection=project(original)
        for cuts in ps:
            result=score(projection,cuts,*baseline(ps,mu,cuts))
            for gain in result['gains_bits'].values():self.assertAlmostEqual(gain,0,12)
    def test_coupled_and_reverse_expected_score_signs(self):
        original,ps,mu=teacher([[[F(9,10),F(1,10)],[F(1,10),F(9,10)]]]*6);projection=project(original);pi=probabilities(mu)
        true_coupled=sum(float(p)*score(projection,cuts,*baseline(ps,mu,cuts))['gains_bits']['total'] for cuts,p in ps.items())
        true_product=sum(float(p)*score(projection,cuts,*baseline(ps,mu,cuts))['gains_bits']['total'] for cuts,p in pi.items())
        self.assertGreater(true_coupled,.1);self.assertLess(true_product,-.1)
        placed=sum(float(p)*score(projection,cuts,*baseline(ps,mu,cuts))['gains_bits']['placement'] for cuts,p in ps.items())
        reverse_placed=sum(float(p)*score(projection,cuts,*baseline(ps,mu,cuts))['gains_bits']['placement'] for cuts,p in pi.items())
        self.assertGreater(placed,.01);self.assertLess(reverse_placed,-.01)
    def test_targets_not_projection_inputs_and_shift_stability(self):
        self.assertEqual(tuple(inspect.signature(project).parameters),('prediction',))
        original,ps,mu=teacher([[[F(3,4),F(1,4)],[F(1,3),F(2,3)]]]*4);projection=project(original)
        changed=copy.deepcopy(original);changed['actual_words']=1000;changed['cuts']=[1,3];self.assertEqual(project(changed),projection)
        changed=copy.deepcopy(original);changed['initial_log_factor']-=10000;changed['log_partition']-=10000
        np.testing.assert_allclose(project(changed)['marginals'],projection['marginals'],atol=1e-10,rtol=0)
        rare=dict(initial_log_factor=0.,potentials=[[[-1000.,0.],[-1000.,0.]]],terminal_logs=[0.,0.],log_partition=0.,marginals=[1.],expected_words=2.)
        p=project(rare);self.assertTrue(math.isfinite(p['binary_log_probabilities'][0][0]));self.assertAlmostEqual(p['binary_log_probabilities'][0][0],-1000.,12)
    def test_support_and_identity_refusals(self):
        original,ps,mu=teacher([[[F(1,2),F(1,2)],[F(1,2),F(1,2)]]]);bad=copy.deepcopy(original);bad['marginals'][0]=.1
        with self.assertRaises(ArithmeticError):project(bad)
        p=project(original)
        for cuts in ((0,),(2,),(1,1)):
            with self.assertRaises(ValueError):score(p,cuts,0.,0.,0.)
        with self.assertRaises(ArithmeticError):score(p,(1,),*baseline(ps,mu,(1,))[:2],100.)
    def test_group_paired_conservation_and_isolation(self):
        rows=[]
        for i,g in enumerate(('a','b','c')):
            losses={'COUPLED':dict(total=2.,placement=1.,count=1.),'PRODUCT':dict(total=3.,placement=1.6,count=1.4)}
            rows.append(dict(group=g,fold=i,n_gaps=10,score=dict(losses_bits=losses,gains_bits=dict(total=1.,placement=.6,count=.4))))
        result=summarize(rows);self.assertAlmostEqual(result['gains']['total']['equal_group'],.1);self.assertAlmostEqual(result['gains']['placement']['low'],.06)
        from tools.audit_E1123 import summarize_independently,close
        close(result,summarize_independently(rows))
        self.assertTrue(result['primary'] and result['placement_support']);self.assertLess(result['max_bootstrap_accounting_residual'],1e-12)
        with self.assertRaises(ValueError):summarize(rows+[dict(rows[0],fold=4)])
        broken=copy.deepcopy(rows);broken[0]['score']['gains_bits']['count']=.5
        with self.assertRaises(ArithmeticError):summarize(broken)
if __name__=='__main__':unittest.main()
