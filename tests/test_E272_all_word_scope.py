import unittest
from fractions import Fraction as F
from hashlib import sha256
from tools.E272_control_spec import select_indices,summarize,CHANNELS,PRIORS,encode
from src.statistics.surface_density_comparison import compare_probabilities
from tools.run_E272_all_word_scope import aggregate

def row(changed=False,positive=True,exact=True,status='COMPLETE'):
    a={}
    for c in CHANNELS:
        for p in PRIORS:a[c+'/'+p]=encode(dict(supported=positive,max_word_posterior=F(1) if positive else None,truth=dict(exact_mode=exact,positive_candidate=positive,in_training_vocabulary=True),comparison=compare_probabilities(F(1,2) if positive else F(),F(1,4))))
    return dict(status=status,changed=changed,original_reference=dict(page_event_path='p'),analyses=a)

class ScopeTests(unittest.TestCase):
    def test_hash_selection(self):
        source=[dict(record_id=str(i)) for i in range(8)];models=[dict(fold=2,target_source_indices=list(range(8)))];expected=sorted(range(8),key=lambda i:(int(sha256(('E272-all-word-held-v1\0'+str(i)).encode()).hexdigest(),16),i))[:3];self.assertEqual(select_indices(source,models,3),[(2,i) for i in expected])
    def test_duplicate_ids_preserved(self):self.assertEqual(select_indices([dict(record_id='a')]*3,[dict(fold=0,target_source_indices=[2,0,1])],3),[(0,0),(0,1),(0,2)])
    def test_insufficient(self):
        with self.assertRaises(ValueError):select_indices([], [dict(fold=0,target_source_indices=[])],1)
    def test_count_invalid(self):
        with self.assertRaises(ValueError):select_indices([],[],0)
    def test_all_complete(self):self.assertTrue(summarize([row(True)],1)['predictive_gates_scored'])
    def test_unresolved_not_zero(self):
        s=summarize([row(True),row(status='RESOURCE_LIMIT')],2);self.assertEqual(s['unresolved_cases'],1);self.assertIsNone(s['predictions']['opportunity_mixture_exact_overall90_and_changed85']);self.assertEqual(s['groups']['OPPORTUNITY_POSITION']['OPEN_M2']['ALL']['records'],1)
    def test_partial(self):self.assertFalse(summarize([row(True)],2)['predictive_gates_scored'])
    def test_zero_counted(self):
        s=summarize([row(True,False,False)],1);g=s['groups']['OPPORTUNITY_POSITION']['OPEN_M2']['ALL'];self.assertEqual(g['exact'],0);self.assertTrue(g['full_canonical_loss_infinite']);self.assertFalse(s['predictions']['opportunity_density_beats_old_both_priors_all_supported'])
    def test_strata(self):
        g=summarize([row(True),row(False)],2)['groups']['OLD_POSITION']['OPEN_M2'];self.assertEqual([g[k]['records'] for k in ('ALL','CHANGED','UNCHANGED')],[2,1,1])
    def test_confident_wrong(self):self.assertEqual(summarize([row(True,True,False)],1)['groups']['OLD_POSITION']['OPEN_M2']['ALL']['wrong_ge99pct'],1)
    def test_no_changed_recovery_gate(self):self.assertFalse(summarize([row()],1)['predictions']['opportunity_mixture_exact_overall90_and_changed85'])
    def test_equal_densities_no_win(self):self.assertFalse(summarize([row(True)],1)['predictions']['opportunity_density_beats_old_both_priors_all_supported'])
    def test_exact_vector_aggregation(self):
        vector=[encode(dict(canonical=w,channel_probabilities={c:q for c in CHANNELS},source_priors={p:s for p in PRIORS})) for w,q,s in [('aa',F(1,2),F(1,4)),('b',F(1,4),F(3,4))]]
        a,post=aggregate(vector,'OPPORTUNITY_POSITION','OPEN_M2');self.assertEqual(a['evidence'],F(5,16));self.assertEqual(a['mode'],'b');self.assertEqual(post,{'aa':F(2,5),'b':F(3,5)});self.assertEqual(a['length_posterior'],{1:F(3,5),2:F(2,5)})
    def test_empty_vector_is_zero_not_length_input(self):
        a,p=aggregate([],'OLD_POSITION','OPEN_M2');self.assertEqual(a['evidence'],0);self.assertIsNone(a['mode']);self.assertEqual(a['length_posterior'],{});self.assertEqual(p,{})

if __name__=='__main__':unittest.main()
