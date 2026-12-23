import unittest
from fractions import Fraction as F
from tools.E225_restart_budget_helpers import extend_starts,select_trials,hydrate_trial,job_specs

class Tests(unittest.TestCase):
    def request(self,n=4,rid='0'*24):return dict(request_id=rid,language='LA',streams=[[0]*120]*n)
    def starts(self):return [list(range(23)) for _ in range(4)]
    def trials(self):return [dict(key=list(range(23)),score=F(1),converged=True,trajectory=[{}]) for _ in range(32)]
    def test_preserved_and_deterministic_starts(self):
        a=extend_starts(self.request(),self.starts());self.assertEqual(a[:4],self.starts());self.assertEqual(a,extend_starts(self.request(),self.starts()));self.assertEqual(len(a),32);self.assertTrue(all(sorted(k)==list(range(23)) for k in a))
    def test_short_and_truth_refused(self):
        with self.assertRaises(ValueError):extend_starts(self.request(1),self.starts())
        r=self.request();r['truth_key']=list(range(23))
        with self.assertRaises(ValueError):extend_starts(r,self.starts())
    def test_score_and_index_selection(self):
        z=self.trials();z[31]['score']=F(2);s=select_trials(z);self.assertEqual(s['chosen_restart'],31);self.assertTrue(s['expanded_score_not_below_baseline']);self.assertEqual(s['proposal_evaluations'],8096)
        z[31]['score']=F(1);self.assertEqual(select_trials(z)['chosen_restart'],0)
    def test_lexical_tie_and_incomplete(self):
        z=self.trials();z[0]['key']=list(reversed(range(23)));z[31]['converged']=False;s=select_trials(z);self.assertEqual(s['chosen_restart'],1);self.assertFalse(s['all_restarts_converged'])
        with self.assertRaises(ValueError):select_trials(z[:31])
    def test_serialized_score_exact(self):
        z=dict(key=list(range(23)),score=[1,3],converged=True,trajectory=[dict(key=list(range(23)),ratio=[1,1],pair=None)])
        h=hydrate_trial(z);self.assertEqual(h['score'],F(1,3));self.assertEqual(h['trajectory'][0]['ratio'],1)
        z['score']=[True,3]
        with self.assertRaises(ValueError):hydrate_trial(z)
    def test_partitions_and_pooled_eligibility(self):
        requests=[self.request(1),self.request(4,'1'*24),self.request(4,'2'*24)];paths={(i,a):f'p{i}_{a}' for i in range(3) for a in ('MATCHING','OTHER_LANGUAGE')};starts={r['request_id']:self.starts() for r in requests};jobs=job_specs(requests,paths,starts)
        self.assertEqual([j['request_index'] for j in jobs],[1,1,2,2]);self.assertEqual([j['partition'] for j in jobs],[0,1,2,3]);self.assertEqual([j['model_language'] for j in jobs],['LA','EN','LA','EN'])

if __name__=='__main__':unittest.main()
