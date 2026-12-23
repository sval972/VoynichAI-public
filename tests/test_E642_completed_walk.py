import unittest,copy
from tools.E642_completed_walk import limits,compare_completed

def completed():
    solver=dict(status='IMPOSSIBLE',witness=None,negative_certificate='COMPLETE_FINITE_SUPPORT_TABLE_SEARCH',nodes=3,states=2,original_domain=12,stop_reason=None)
    return dict(status='IMPOSSIBLE',stop_reason=None,witness=None,full_sparse_key=None,nodes=3,states=2,original_domain=12,max_expanded_units=1,parent_status='NOT_INFERRED',negative_certificate='ALL_SPARSE_EXPANSION_BRANCHES_COMPLETELY_REJECTED',branches=[dict(expanded_unit=0,status='IMPOSSIBLE',solver_result=solver)])

class CompletedWalkTests(unittest.TestCase):
    def test_only_completed_negatives_eligible(self):
        for edit in [dict(status='POSSIBLE'),dict(status='UNKNOWN_CENSORED'),dict(stop_reason='TIME_CAP'),dict(nodes=True),dict(states=100001)]:
            with self.assertRaises(ValueError):limits(dict(completed(),**edit))
    def test_zero_floor_still_requires_exact_zero(self):
        old=dict(completed(),nodes=0,states=0,branches=[]);self.assertEqual(limits(old),dict(max_nodes=1,max_states=1,max_seconds=60));self.assertEqual(compare_completed(old,old)['status'],'EXACT_COMPLETED_WALK');self.assertEqual(compare_completed(old,dict(old,nodes=1))['status'],'MISMATCH')
    def test_recording_metadata_can_differ(self):
        old=completed();new=copy.deepcopy(old);new['seconds']=40;new['branches'][0]['solver_result']['refutation']={'format':'data'};self.assertEqual(compare_completed(old,new)['status'],'EXACT_COMPLETED_WALK')
    def test_extra_total_step_or_state_rejected(self):
        old=completed()
        for edit in [dict(nodes=4),dict(states=3)]:self.assertEqual(compare_completed(old,dict(old,**edit))['status'],'MISMATCH')
    def test_missing_or_changed_branch_rejected(self):
        old=completed();new=copy.deepcopy(old);new['branches'][0]['expanded_unit']=1;self.assertEqual(compare_completed(old,new)['status'],'MISMATCH');self.assertEqual(compare_completed(old,dict(old,branches=[]))['status'],'MISMATCH')
    def test_changed_inner_work_rejected(self):
        old=completed();new=copy.deepcopy(old);new['branches'][0]['solver_result']['states']=1;self.assertEqual(compare_completed(old,new)['status'],'MISMATCH')

if __name__=='__main__':unittest.main()
