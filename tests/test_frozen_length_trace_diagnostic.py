import copy,unittest
from src.statistics.frozen_length_trace_diagnostic import diagnose,aggregate

def blank():
    return dict(status='UNKNOWN_CENSORED',stop_reason='CASE_TIME_CAP',attempts=[],
                verified_cubes=[],unknown_profiles=[],final_scheduler=None,seconds=10.0)
def attempt(t,verified=False):
    return dict(proposal=dict(status='POSSIBLE',stop_reason=None,seconds=2.0,
                             unit_lengths=t,private_result=dict(seconds=1.0,nodes=7,states=3)),
                profile_result=dict(status='IMPOSSIBLE' if verified else 'UNKNOWN_CENSORED',
                                    stop_reason=None if verified else 'TIME_CAP',seconds=3.0,
                                    decision=dict(nodes=9,states=4)),
                generalization=dict(status='GENERALIZED',reason=None,seconds=1.0,
                                    proof=dict(assumptions=[[0,2]])) if verified else None,
                cube_verification=dict(status='VERIFIED',reason=None,seconds=1.0) if verified else None,
                unknown_profiles_discharged=[])
def check(r):return diagnose([0,1],[[0,'a'],[1,'bc']],[[0]],r)
class DiagnosticTests(unittest.TestCase):
    def test_absent_proposal_is_null(self):
        d=check(blank());self.assertIsNone(d['best_all_unit_distance']);self.assertFalse(d['teacher_observed_lengths_ever_proposed'])
    def test_unused_unit_not_observed(self):
        r=blank();r['attempts']=[attempt([1,1])];r['unknown_profiles']=[[1,1]];d=check(r)
        self.assertEqual(d['best_observed_unit_distance'],0);self.assertEqual(d['best_all_unit_distance'],1)
    def test_first_and_best_are_different(self):
        r=blank();r['seconds']=20;r['attempts']=[attempt([2,1]),attempt([1,2])];r['unknown_profiles']=[[2,1],[1,2]]
        d=check(r);self.assertEqual(d['first_all_unit_distance'],2);self.assertEqual(d['best_all_unit_distance'],0)
    def test_accepted_cube_leaves_teacher(self):
        r=blank();r['attempts']=[attempt([2,1],True)];r['verified_cubes']=[r['attempts'][0]['generalization']['proof']]
        self.assertEqual(check(r)['cube_sizes'],{'1':1})
    def test_teacher_exclusion_rejected(self):
        r=blank();r['attempts']=[attempt([1,2],True)];r['attempts'][0]['generalization']['proof']['assumptions']=[[0,1]];r['verified_cubes']=[{}]
        with self.assertRaises(ValueError):check(r)
    def test_nested_time_not_added_twice(self):
        r=blank();r['attempts']=[attempt([1,1])];r['unknown_profiles']=[[1,1]];d=check(r)
        self.assertEqual(sum(d['time_partition'].values()),10);self.assertEqual(d['time_partition']['residual_filter_bookkeeping'],5)
        self.assertEqual(d['nested_private_proposal_seconds'],1)
    def test_missing_stages(self):
        r=blank();a=attempt([1,1]);a['profile_result']=None;r['attempts']=[a];r['unknown_profiles']=[[1,1]]
        self.assertEqual(check(r)['attempts'][0]['stages']['exact_profile']['status'],'NOT_RUN')
    def test_discharge(self):
        r=blank();r['seconds']=20;r['attempts']=[attempt([2,2]),attempt([2,1],True)]
        r['attempts'][1]['unknown_profiles_discharged']=[[2,2]];r['verified_cubes']=[r['attempts'][1]['generalization']['proof']]
        self.assertEqual(check(r)['discharges'],1)
    def test_unaccounted_backlog_rejected(self):
        r=blank();r['unknown_profiles']=[[1,1]]
        with self.assertRaises(ValueError):check(r)
    def test_negative_residual_rejected(self):
        r=blank();r['seconds']=1;r['attempts']=[attempt([1,1])];r['unknown_profiles']=[[1,1]]
        with self.assertRaises(ValueError):check(r)
    def test_final_proposal_partition(self):
        r=blank();r['final_scheduler']=dict(proposal=dict(status='UNKNOWN_CENSORED',stop_reason='LENGTH_PROJECTION_TIME_CAP',seconds=4,private_result=None),verification=None)
        d=check(r);self.assertEqual(d['time_partition']['proposal'],4);self.assertEqual(d['final_stages']['verification']['status'],'NOT_RUN')
    def test_aggregate_missing_cases(self):
        d=aggregate([check(blank()),check(blank())]);self.assertEqual(d['cases_without_proposals'],2);self.assertEqual(d['case_seconds'],20)
