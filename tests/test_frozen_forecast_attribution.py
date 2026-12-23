import unittest
from copy import deepcopy
from src.statistics.frozen_forecast_attribution import diagnose,decompositions
def inputs(target='abce',output='abcd',model='END_GLOBAL'):
    f=dict(pair_id='x',input='abcd',target=target,changed=target!='abcd',prefix_context='START',suffix_context='END')
    p=dict(model=model,held_group='g',prediction={'output':output},input_seen_in_training=False)
    def cell(key,values):return dict(key=key,emissions=[dict(output=v,count=n,pair_ids=[]) for v,n in values])
    fit=dict(global_cells=[cell(['PREFIX','a'],[('a',2)]),cell(['SUFFIX','d'],[('d',2),('e',1)])],context_cells=[])
    return f,p,fit
class FrozenAttributionTests(unittest.TestCase):
    def test_available_not_chosen(self):self.assertEqual(diagnose(*inputs())['bucket'],'AVAILABLE_BUT_NOT_CHOSEN')
    def test_missing(self):self.assertEqual(diagnose(*inputs(target='abcf'))['bucket'],'MISSING_SELECTED_EMISSION_SUPPORT')
    def test_no_core(self):self.assertEqual(diagnose(*inputs(target='axye'))['bucket'],'NO_CORE_DECOMPOSITION')
    def test_correct_priority(self):self.assertEqual(diagnose(*inputs(target='abcd'))['bucket'],'CORRECT_FROZEN_OUTPUT')
    def test_identity_policy(self):self.assertEqual(diagnose(*inputs(model='ID'))['bucket'],'ID_POLICY_MISS')
    def test_short_policy(self):
        f,p,t=inputs();f.update(input='ab',target='ac',changed=True);p['prediction']['output']='ab';self.assertEqual(diagnose(f,p,t)['bucket'],'SHORT_INPUT_POLICY_MISS')
    def test_threshold_exact_two(self):
        f,p,t=inputs(model='END_CONTEXT');t['context_cells']=[dict(key=['SUFFIX','d','END'],emissions=[dict(output='d',count=2,pair_ids=[])])]
        r=diagnose(f,p,t);self.assertTrue(r['target_support_lost_by_context']);self.assertEqual(r['edge_supports']['SUFFIX']['selected_tier'],'CONTEXT')
    def test_one_context_falls_back(self):
        f,p,t=inputs(model='END_CONTEXT');t['context_cells']=[dict(key=['SUFFIX','d','END'],emissions=[dict(output='d',count=1,pair_ids=[])])]
        self.assertEqual(diagnose(f,p,t)['edge_supports']['SUFFIX']['selected_tier'],'GLOBAL')
    def test_duplicate_core_preserved(self):self.assertGreater(len(decompositions('aaa','aaaa')),1)
    def test_empty_emission(self):self.assertEqual(decompositions('abcd','bc'),[dict(prefix='',suffix='',core_start=0)])
    def test_full_product_equivalence(self):
        source='abcd';core='bc';prefixes=['','a','xx'];suffixes=['','d','e'];outputs={p+core+s for p in prefixes for s in suffixes}
        for target in list(outputs)+['abc','xyz','abcex']:
            via=any(d['prefix'] in prefixes and d['suffix'] in suffixes for d in decompositions(source,target));self.assertEqual(via,target in outputs)
    def test_immutable(self):
        args=inputs();before=deepcopy(args);diagnose(*args);self.assertEqual(args,before)
if __name__=='__main__':unittest.main()
