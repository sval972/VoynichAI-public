import unittest,copy
from src.statistics.proof_guided_length_search import search_length_profiles
from tools.E648_independent_ledger import audit_ledger

class LedgerTests(unittest.TestCase):
    def test_unknown_cannot_be_negative(self):
        u=[0,1];a=list('ab');g=[[[[0,'a']]],[[[1,'b']]]];r=search_length_profiles(u,a,g,exact_max_nodes=1);self.assertEqual(audit_ledger(u,a,g,r)['unresolved_profiles'],1);bad=copy.deepcopy(r);bad['status']='IMPOSSIBLE';bad['stop_reason']='VERIFIED_SCHEDULER_AND_CUBE_LEDGER'
        with self.assertRaises(AssertionError):audit_ledger(u,a,g,bad)
    def test_cannot_invent_permanent_exclusion(self):
        u=[0,1,2];a=list('ab');g=[];r=search_length_profiles(u,a,g);self.assertGreater(audit_ledger(u,a,g,r)['verified_cubes'],0);bad=copy.deepcopy(r);bad['verified_cubes'][0]['assumptions']=[]
        with self.assertRaises(AssertionError):audit_ledger(u,a,g,bad)

if __name__=='__main__':unittest.main()
