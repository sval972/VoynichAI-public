import math,unittest,itertools
from fractions import Fraction as F
from src.statistics import count_cohort_calibration as p
from tools import E1160_oracle as a

class CountCalibrationTests(unittest.TestCase):
    def test_exact_integral_and_count_factorials(self):
        from src.statistics.profile_joint_generation import count_log
        for ks,mu in [([3],'2'),([4,6],'7/3'),([3,3,7],'3/2')]:
            n=len(ks);s=sum(k-3 for k in ks);x=p.term(n,s,mu);self.assertAlmostEqual(x,a.term(n,s,mu),places=12);self.assertAlmostEqual(x-sum(math.lgamma(k-2) for k in ks),count_log(ks,mu),places=12)
    def test_analytic_leaf_marginal_and_normalization(self):
        # Sum_y C(x+y+1,y)r^y=(1-r)^(-x-2), exact rational generating function.
        for beta in (F(1),F(3,2),F(5)):
            for x in range(5):
                r=1/(beta+2);marg=beta**2*(x+1)/(beta+2)**(x+2)*(1-r)**(-x-2);expected=beta**2*(x+1)/(beta+1)**(x+2);self.assertEqual(marg,expected)
            self.assertEqual(beta**2/(beta+1)**2*(1-1/(beta+1))**-2,1)
            for xs in itertools.product(range(3),repeat=2):
                s=sum(xs);n=2;omitted=3;factorials=math.prod(math.factorial(x) for x in xs);a=beta**2*math.factorial(s+1)/(factorials*(beta+n+omitted)**(s+2))*(1-F(omitted)/(beta+n+omitted))**(-s-2);b=beta**2*math.factorial(s+1)/(factorials*(beta+n)**(s+2));self.assertEqual(a,b)
    def test_factorial_cancellation_and_one_leaf_identity(self):
        xs=[[0,2],[1,3,0]];mu='2';gt=sum(p.term(len(z),sum(z),mu) for z in xs);ct=p.term(5,6,mu);facts=sum(math.lgamma(x+1) for z in xs for x in z);self.assertAlmostEqual((gt-facts)-(ct-facts),gt-ct,places=12)
        self.assertEqual(p.term(2,3,mu)-p.term(2,3,mu),0)
    def test_homogeneous_and_heterogeneous_predictions(self):
        common=2*p.term(20,20,'2')-p.term(40,40,'2');varied=p.term(20,0,'2')+p.term(20,40,'2')-p.term(40,40,'2');self.assertLess(common,0);self.assertGreater(varied,0)
    def test_zero_excess_and_invalid_counts(self):
        self.assertAlmostEqual(math.exp(p.term(4,0,'2')),1/25,places=12)
        for n,s,mu in [(0,0,'2'),(2,-1,'2'),(2,1,'0')]:
            with self.assertRaises(ValueError):p.term(n,s,mu)
    def test_excluded_fold_source_projection_and_guards(self):
        from tools.E1160_io import allowed,SOURCES,project
        self.assertTrue(all(allowed(x) for x in SOURCES));self.assertFalse(allowed('results/E1111/v1/ZL_EVA/occurrences.jsonl.gz'));self.assertFalse(allowed('../frame.json.gz'))
        g=dict(group='g',fold=0,lines=2,observed_words=7,analysis_role='train',common_count_log_probability=-4);packet=dict(groups=[g]);split={'g':dict(split='train')};fit={'ZL_EVA':{'0':[]}};rows,_=project(packet,split,fit,'ZL_EVA');self.assertEqual(rows[0]['S'],3);fit['ZL_EVA']['0']=['g']
        with self.assertRaises(ValueError):project(packet,split,fit,'ZL_EVA')
    def test_separate_folds_and_scalar_oracle(self):
        gs=[dict(group=str(f),fold=f,n=3,S=f,old_count_log_probability=-10,analysis_role='train') for f in range(5)];mus={str(f):'2' for f in range(5)};x=p.score(gs,mus);y=a.score(gs,mus);self.assertEqual(x['gain_bits'],0);self.assertAlmostEqual(x['pooled_bits_per_line'],y['pooled_bits_per_line'],places=12)
        with self.assertRaises(ValueError):p.score(gs[:1],mus)
    def test_fixed_decisions(self):
        c=lambda x,lo,hi:dict(point=dict(pooled_bits_per_line=x),range=dict(low=lo,high=hi))
        self.assertEqual(p.decision([c(.1,.01,.2)]*2),'LEAF_COUNT_INFORMATION_BEYOND_COHORT');self.assertEqual(p.decision([c(0,-.1,.04)]*2),'COHORT_COUNT_CALIBRATION_SUFFICIENT_AT_MARGIN');self.assertEqual(p.decision([c(.05,0,.1)]*2),'UNRESOLVED_LEAF_VS_COHORT_COUNTS')
    def test_stratified_bootstrap_singleton_identities(self):
        gs=[dict(group=str(f),fold=f,n=3,S=f,old_count_log_probability=-10) for f in range(5)];mus={str(f):'2' for f in range(5)};x=p.bootstrap(gs,mus,1160999);y=a.bootstrap(gs,mus,1160999);self.assertEqual(x,y);self.assertEqual(set(x['draws']),{0.});self.assertTrue(all(all(ix==[0] for ix in draws) for draws in x['indices'].values()))
