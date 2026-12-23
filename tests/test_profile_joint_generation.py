import unittest,itertools,math,copy
from fractions import Fraction as F
import numpy as np
from src.statistics.profile_joint_generation import counts,count_log,densities,statistics,decision
from tools.E1143_io import allowed,seeds

class ProfileJointTests(unittest.TestCase):
    def test_finite_shared_vs_iid_same_line_and_D_different_C(self):
        lines={'A':'a aa b','B':'c d ee'};shared=[];iid=[]
        for a,b in itertools.product('AB',repeat=2):
            s=statistics({'g':[lines[a],lines[b]]});iid.append(s)
            if a==b:shared.append(s)
        for xs in (shared,iid):self.assertAlmostEqual(sum(x['D']['D'] for x in xs)/len(xs),-.5)
        self.assertAlmostEqual(sum(x['C']['C'] for x in shared)/2,1/3);self.assertAlmostEqual(sum(x['C']['C'] for x in iid)/4,1/6)
        for j in (0,1):
            self.assertEqual({c:sum((a,b)[j]==c for a,b in itertools.product('AB',repeat=2))/4 for c in 'AB'},{'A':.5,'B':.5})

    def test_count_pairing_and_state_lifetime(self):
        groups={'a':[{},{}],'b':[{}]};r=np.random.Generator(np.random.PCG64(8));s=np.random.Generator(np.random.PCG64(8));x=counts(r,groups,'8');self.assertEqual(x,counts(s,groups,'8'));self.assertEqual(r.bit_generator.state,s.bit_generator.state)
        rows=[dict(sample={'k':3},**{'class':c},component_log_probabilities={'A':-1.,'B':-2.}) for c in ('A','B')]
        with self.assertRaises(ValueError):densities(rows,'1/2','8','GROUP_STYLE')
        self.assertLess(densities(rows,'1/2','8','IID_STYLE')['full_group_log_probability'],0)

    def test_count_integral_and_integrated_path_bound(self):
        ks=[3,7,5];beta=F(2,9);S=sum(k-3 for k in ks);exact=math.lgamma(2+S)-math.lgamma(2)+2*math.log(float(beta))-(2+S)*math.log(float(beta+3))-sum(math.lgamma(k-2) for k in ks)
        self.assertAlmostEqual(count_log(ks,'9'),exact,places=12)
        rows=[dict(sample={'k':k},**{'class':'A'},component_log_probabilities={'A':-2.-j,'B':-3.+j/4}) for j,k in enumerate(ks)]
        for m in ('GROUP_STYLE','IID_STYLE'):
            z=densities(rows,'2/3','9',m);self.assertGreaterEqual(z['full_group_log_probability'],z['selected_classpath_log_probability'])
        one=rows[:1];self.assertEqual(densities(one,'2/3','9','GROUP_STYLE'),densities(one,'2/3','9','IID_STYLE'))

    def test_joint_positive_negative_and_partial_not_rescue(self):
        c=dict(GROUP_STYLE=dict(C={'flag':'NOT_FLAGGED_BY_THIS_CHECK','reference':{'C':dict(low=.006,high=.010,median=.008,observed=.008)}},D={'flag':'NOT_FLAGGED_BY_THIS_CHECK','D':dict(low=.3,high=.7,median=.5,observed=.5)}),IID_STYLE=dict(C={'flag':'UNDER','reference':{'C':dict(median=.004)}}))
        self.assertTrue(decision([c,c])['outcome'].endswith('_MET'));self.assertTrue(decision([c,c])['recurrence_contrast'].endswith('SUPPORTED'))
        b=copy.deepcopy(c);b['GROUP_STYLE']['D']['D']['observed']=1.;b['GROUP_STYLE']['D']['flag']='UNDER';z=decision([b,b]);self.assertTrue(z['outcome'].endswith('NOT_MET'));self.assertTrue(z['recurrence_contrast'].endswith('SUPPORTED'))
        b=copy.deepcopy(c);b['GROUP_STYLE']['C']['reference']['C']['observed']=.0095;self.assertTrue(decision([b,b])['outcome'].endswith('NOT_MET'))

    def test_source_guards_and_distinct_seeds(self):
        for p in ('results/E007/v1/metadata_loci.jsonl.gz','results/E1142/v1/ZL_EVA/teacher.json','results/E1141/v1/ZL_EVA/fold0/cohort_0.json.gz','results/E1135/v1/x','data/raw/a','../results/E1122/x'):self.assertFalse(allowed(p),p)
        self.assertTrue(allowed('results/E1142/v1/IT_EVA/fold2/fit.json.gz'));self.assertTrue(allowed('results/E1141/v1/IT_EVA/observed.json'))
        ss=[s for v,f,r in itertools.product(range(2),range(5),range(39)) for s in seeds(v,f,r)];self.assertEqual(len(ss),len(set(ss)))
