import unittest,copy
from src.statistics.finite_support_table_refutation_decision import decide_tables
from src.statistics.finite_support_table_bitset_decision import decide_tables as old
from src.statistics.finite_support_refutation_verifier import verify_refutation

class RefutationTests(unittest.TestCase):
    def spec(self):return dict(unit_inventory=[0,1],atom_alphabet=list('abc'),groups=[[[[0,'a']],[[0,'b']]],[[[0,'a'],[1,'b']],[[0,'b'],[1,'a']]],[[[1,'c']]]],max_codeword_length=2)
    def negative(self,s=None):
        s=s or self.spec();r=decide_tables(**s);self.assertEqual(r['status'],'IMPOSSIBLE');self.assertEqual(verify_refutation(**s,refutation=r['refutation'])['status'],'VERIFIED');return s,r['refutation']
    def test_empty_factor(self):self.negative(dict(self.spec(),groups=[[]]))
    def test_original_trajectory_and_postorder(self):
        s,r=self.negative();a=decide_tables(**s);b=old(**s)
        for k in ['status','witness','negative_certificate','nodes','states','original_domain','stop_reason']:self.assertEqual(a[k],b[k])
        self.assertTrue(any(n['children'] for n in r['nodes']))
    def test_duplicate_first_input_index(self):
        s=self.spec();s['groups'][0]*=2;self.negative(s)
    def test_shared_subproof(self):
        s=dict(unit_inventory=[0,1],atom_alphabet=list('abc'),groups=[[[[0,'a']],[[1,'b']]],[[[0,'a']],[[1,'c']]],[[[0,'b']],[[1,'b']]],[[[0,'b']],[[1,'c']]]]);ss,r=self.negative(s);r=copy.deepcopy(r);self.assertEqual(r['nodes'][0]['bindings'],[[0,'a'],[1,'b']]);self.assertEqual(r['nodes'][2]['bindings'],[[1,'b']]);r['nodes'][2]['factor_index']=1;r['nodes'][2]['children']=[[0,0]];self.assertEqual(verify_refutation(**s,refutation=r)['status'],'VERIFIED')
    def test_base_assignments(self):self.negative(dict(self.spec(),base_bindings=[[0,'c']]))
    def test_capacity_failure(self):
        s=dict(unit_inventory=[0,1],atom_alphabet=['a'],groups=[],max_codeword_length=1);ss,r=self.negative(s);self.assertEqual(r['kind'],'CAPACITY')
    def test_large_unused_alphabet(self):
        s=dict(self.spec(),unit_inventory=list(range(37)),atom_alphabet=[chr(0xe000+i) for i in range(242)]+list('abc'));self.negative(s)
    def test_censor_has_no_refutation(self):
        r=decide_tables(**self.spec(),max_nodes=1);self.assertEqual(r['status'],'UNKNOWN_CENSORED');self.assertIsNone(r['refutation'])
    def test_omitted_compatible_branch_rejected(self):
        s,r=self.negative();r=copy.deepcopy(r);n=next(n for n in r['nodes'] if n['children']);n['children'].pop();self.assertEqual(verify_refutation(**s,refutation=r)['status'],'INVALID')
    def test_altered_child_assignment_rejected(self):
        s,r=self.negative();r=copy.deepcopy(r);n=next(n for n in r['nodes'] if n['bindings']);n['bindings'][0][1]='cc';self.assertEqual(verify_refutation(**s,refutation=r)['status'],'INVALID')
    def test_cycle_and_changed_predicate_rejected(self):
        s,r=self.negative();changed=copy.deepcopy(r);ni=next(i for i,n in enumerate(changed['nodes']) if n['children']);changed['nodes'][ni]['children'][0][1]=ni;self.assertEqual(verify_refutation(**s,refutation=changed)['status'],'INVALID');self.assertEqual(verify_refutation(**dict(s,atom_alphabet=list('abcd')),refutation=r)['status'],'INVALID')

if __name__=='__main__':unittest.main()
