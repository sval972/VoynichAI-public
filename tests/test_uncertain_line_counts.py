import unittest,copy
from src.statistics import uncertain_line_counts as u

class UncertainCountsTests(unittest.TestCase):
    def fixture(self):
        row=dict(locus='g.1',page='g',group='g',fold=0,policies={u.POLICIES[0]:dict(source_index=2,tokens=['a','b','c','d']),u.POLICIES[1]:dict(source_index=9,tokens=['ab','c','d'])});scope=dict(group_folds={'g':0},fit_groups={'0':[]});split={'g':dict(split='train',pages=['g'])};return dict(selected=[row],excluded=[]),scope,split
    def test_paired_changed_first_boundary_and_no_spelling_features(self):
        p,s,m=self.fixture();a=u.project(p,s,m);self.assertEqual([a['rows'][v][0]['K'] for v in u.POLICIES],[4,3]);self.assertEqual(a,u.project(p,s,m,True));self.assertFalse(a['readiness']['ready'])
        for v in u.POLICIES:p['selected'][0]['policies'][v]['tokens']=['different']*len(p['selected'][0]['policies'][v]['tokens'])
        self.assertEqual(a,u.project(p,s,m));self.assertNotIn('tokens',a['rows'][u.POLICIES[0]][0])
    def test_train_fit_policy_and_duplicate_barriers(self):
        p,s,m=self.fixture();m['g']['split']='validation'
        with self.assertRaises(ValueError):u.project(p,s,m)
        m['g']['split']='train';s['fit_groups']['0']=['g']
        with self.assertRaises(ValueError):u.project(p,s,m)
        s['fit_groups']['0']=[];p['selected'].append(copy.deepcopy(p['selected'][0]))
        with self.assertRaises(ValueError):u.project(p,s,m)
        p,s,m=self.fixture();del p['selected'][0]['policies'][u.POLICIES[1]]
        with self.assertRaises(ValueError):u.project(p,s,m)
    def test_exclusions_retained_and_disjoint(self):
        p,s,m=self.fixture();e=dict(locus='g.2',group='g',reason='IDENTICAL_TOKENIZATION',source_indices=[3,8]);p['excluded']=[e];out=u.project(p,s,m);self.assertEqual(out['excluded'],[e]);self.assertEqual(out['readiness']['exclusions'],{'IDENTICAL_TOKENIZATION':1});p['excluded'][0]['locus']='g.1'
        with self.assertRaises(ValueError):u.project(p,s,m)
    def test_count_aggregate_and_paired_bootstrap(self):
        mus={str(f):'2' for f in range(5)};rows=[dict(group=str(f),fold=f,K=3+f,source_index=f) for f in range(5)];a=u.aggregate(rows,mus);b=u.aggregate(rows,mus,True)
        for x,y in zip(a,b):self.assertAlmostEqual(x['old_count_log_probability'],y['old_count_log_probability'],places=12)
        p=u.bootstrap(a,mus,1162999);q=u.bootstrap(b,mus,1162999,True);self.assertEqual(p['indices'],q['indices']);self.assertEqual(set(p['draws']),{0.});self.assertEqual(set(q['draws']),{0.})
    def test_both_policy_decisions_no_policy_rescue(self):
        cs=[dict(policy=v,point=dict(pooled_bits_per_line=.1),range=dict(low=.01,high=.2)) for v in u.POLICIES];self.assertEqual(u.decision(cs),'COUNT_HETEROGENEITY_ROBUST_TO_UNCERTAIN_GAPS');cs[1]['range']['low']=0;self.assertEqual(u.decision(cs),'COUNT_ROBUSTNESS_CRITERION_NOT_MET')
