import unittest,itertools,math,copy
from fractions import Fraction as F
from src.statistics.cohort_shape_calibration import fold_score,score,bootstrap,decision
from tools.E1157_oracle import fold_score as other_fold,score as other_score,bootstrap as other_bootstrap

def leaf(name,x,fold=0):
    return dict(group=name,fold=fold,observed_words=1,common_count_log_probability=0.,class_log_sums=dict(A=math.log(.9 if x else .1),B=math.log(.1 if x else .9)))

class CohortTests(unittest.TestCase):
    def test_exact_normalization_and_whole_leaf_marginals(self):
        total=[0.,0.];marg=[0.,0.]
        for xs in itertools.product((0,1),repeat=3):
            gs=[leaf(str(i),x) for i,x in enumerate(xs)];r=fold_score(gs,'2/5');pa=[F(9,10) if x else F(1,10) for x in xs];pb=[1-p for p in pa];group=math.prod(F(2,5)*a+F(3,5)*b for a,b in zip(pa,pb));cohort=F(2,5)*math.prod(pa)+F(3,5)*math.prod(pb);self.assertAlmostEqual(math.exp(r['group_log_probability']),float(group),places=13);self.assertAlmostEqual(math.exp(r['cohort_log_probability']),float(cohort),places=13)
            for j,key in enumerate(('group_log_probability','cohort_log_probability')):total[j]+=math.exp(r[key]);marg[j]+=math.exp(r[key]) if xs[0] else 0.
        for x in total:self.assertAlmostEqual(x,1.,places=13)
        for x in marg:self.assertAlmostEqual(x,float(F(2,5)*F(9,10)+F(3,5)*F(1,10)),places=13)
    def test_homogeneous_versus_heterogeneous_predictions(self):
        self.assertLess(fold_score([leaf('a',1),leaf('b',1)],'2/5')['gain_bits'],0);self.assertGreater(fold_score([leaf('a',1),leaf('b',0)],'2/5')['gain_bits'],0)
    def test_singleton_equal_components_and_count_mass(self):
        g=leaf('a',1);self.assertAlmostEqual(fold_score([g],'2/5')['gain_bits'],0.,places=12);same=[dict(g,class_log_sums=dict(A=-2.,B=-2.))]*3;self.assertAlmostEqual(fold_score(same,'2/5')['gain_bits'],0.,places=12);x=[leaf('a',1),leaf('b',0)];a=fold_score(x,'2/5');y=[dict(g,common_count_log_probability=-33.5) for g in x];b=fold_score(y,'2/5');self.assertAlmostEqual(a['gain_bits'],b['gain_bits'],places=12)
    def fixture(self):
        gs=[leaf(f'f{f}_{i}',i%2,f) for f in range(5) for i in range(3)];pi={str(f):str(F(f+2,10)) for f in range(5)};return gs,pi
    def test_fold_isolation_and_alternate_arithmetic(self):
        gs,pi=self.fixture();a=score(gs,pi);b=other_score(gs,pi)
        for f in range(5):self.assertEqual(a['folds'][str(f)]['groups'],3);self.assertAlmostEqual(a['folds'][str(f)]['gain_bits'],other_fold([g for g in gs if g['fold']==f],pi[str(f)])['gain_bits'],places=12)
        self.assertAlmostEqual(a['gain_bits'],b['gain_bits'],places=12);self.assertEqual(a['observed_words'],15)
    def test_stratified_bootstrap_repeated_clusters(self):
        gs,pi=self.fixture();a=bootstrap(gs,pi,1157999);b=other_bootstrap(gs,pi,1157999);self.assertEqual(a['indices'],b['indices']);self.assertTrue(all(len(row)==3 for xs in a['indices'].values() for row in xs));self.assertLess(max(abs(x-y) for x,y in zip(a['draws'],b['draws'])),1e-12);self.assertTrue(any(len(set(row))<len(row) for row in a['indices']['0']))
    def test_decisions_and_no_false_equivalence(self):
        pos=dict(point=dict(pooled_bits_per_word=.03),range=dict(low=.02,high=.04));small=dict(point=dict(pooled_bits_per_word=.002),range=dict(low=-.002,high=.008));wide=dict(point=dict(pooled_bits_per_word=.002),range=dict(low=-.01,high=.03));self.assertEqual(decision([pos,pos]),'LEAF_SPECIFIC_SHAPE_INFORMATION_BEYOND_COHORT');self.assertEqual(decision([small,small]),'COHORT_CALIBRATION_SUFFICIENT_AT_MARGIN');self.assertEqual(decision([wide,small]),'UNRESOLVED_LEAF_VS_COHORT_SHAPE')
    def test_raw_protected_and_path_traversal_refused_before_read(self):
        from tools.E1157_io import named,allowed
        for p in ('results/E1156/v1/ZL_EVA/group_f13.json','results/E1111/v1/ZL_EVA/occurrences.jsonl.gz','data/raw/a','../results/E1155/v1/ZL_EVA/group_f1.json'):
            self.assertFalse(allowed(p))
            with self.assertRaises(PermissionError):named(p,{})
        with self.assertRaises(PermissionError):named('results/E1155/v1/ZL_EVA/group_f13.json',{})
    def test_inventory_prefix_and_no_unadmitted_groups(self):
        from unittest.mock import patch
        from tools.E1157_io import inventory
        path='results/E1155/v1/ZL_EVA/group_f1.json';record=dict(group='f1',fold=0,lines=3);split={'f1':dict(split='train')};fit={'ZL_EVA':{'0':['f2']}}
        with patch('tools.E1157_io.named',return_value=record):
            parents,ready=inventory('ZL_EVA',{path:'hash'},split,fit);self.assertEqual(len(parents),1);self.assertFalse(ready['ready']);split['f1']['split']='validation'
            with self.assertRaises(AssertionError):inventory('ZL_EVA',{path:'hash'},split,fit)
