import unittest,copy
from src.statistics.boolean_path_key import encode,solve,check_model,extract_key_path

def tiny():
    return dict(complete=True,root_viable=True,states=[[0,'']],edges=[[dict(record=0,to=None,end=1,assignments=[[0,0]])]],expanded=[True])

class TestBooleanPathKey(unittest.TestCase):
    def test_true(self):self.assertEqual(solve([[1]],1)['status'],'SAT')
    def test_false(self):self.assertEqual(solve([[1],[-1]],1)['status'],'UNSAT')
    def test_branch_unsat(self):self.assertEqual(solve([[1,2],[-1,2],[1,-2],[-1,-2]],2)['status'],'UNSAT')
    def test_decision_censor(self):self.assertEqual(solve([[1,2]],2,max_decisions=0)['reason'],'DECISION_CAP')
    def test_time_censor(self):self.assertEqual(solve([[1]],1,seconds_cap=0)['reason'],'TIME_CAP')
    def test_bad_model(self):self.assertFalse(check_model([[1]],[False]))
    def test_cardinality(self):
        e=encode(tiny(),1,2,1);r=solve(e['clauses'],len(e['variables']));self.assertEqual(extract_key_path(e,r['model'],tiny())[0],[0])
    def test_full_map_blocking(self):
        e=encode(tiny(),1,2,1);self.assertEqual(solve(e['clauses']+[[-e['key_variables'][0][0]]],len(e['variables']))['status'],'UNSAT')
    def test_no_root(self):
        g=dict(complete=True,root_viable=False,states=[],edges=[],expanded=[]);e=encode(g,1,2,1);self.assertEqual(solve(e['clauses'],len(e['variables']))['status'],'UNSAT')
    def test_incomplete_rejected(self):
        g=tiny();g['complete']=False
        with self.assertRaises(ValueError):encode(g,1,2,1)
    def test_cycle_rejected(self):
        g=tiny();g['edges'][0][0].update(to=0,end=0)
        with self.assertRaises(ValueError):encode(g,1,2,1)
    def test_zero_emission_rank(self):
        g=dict(complete=True,root_viable=True,states=[[0,''],[1,'a'],[1,'']],edges=[[dict(record=0,to=1,end=1,assignments=[[0,0]])],[dict(record=1,to=2,end=1,assignments=[])],[dict(record=2,to=None,end=2,assignments=[[1,1]])]],expanded=[True]*3)
        e=encode(g,2,2,2);r=solve(e['clauses'],len(e['variables']));self.assertEqual(extract_key_path(e,r['model'],g)[0],[0,1])
    def test_global_injection(self):
        g=tiny();g['edges'][0][0]['assignments']=[[0,0],[1,0]]
        with self.assertRaises(ValueError):encode(g,2,2,1)
    def test_parallel_derivations(self):
        g=tiny();g['edges'][0].append(dict(record=1,to=None,end=1,assignments=[[0,0]]));e=encode(g,1,2,1);r=solve(e['clauses'],len(e['variables']));self.assertEqual(extract_key_path(e,r['model'],g)[0],[0]);self.assertEqual(solve(e['clauses']+[[-e['key_variables'][0][0]]],len(e['variables']))['status'],'UNSAT')
    def test_input_immutable(self):
        g=tiny();old=copy.deepcopy(g);encode(g,1,2,1);self.assertEqual(g,old)
    def test_invalid_model_rejected(self):
        g=tiny();e=encode(g,1,2,1)
        with self.assertRaises(ValueError):extract_key_path(e,[False]*len(e['variables']),g)
