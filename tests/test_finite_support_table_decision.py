import unittest,math
from src.statistics.finite_support_table_decision import decide_tables

class FiniteSupportTableTests(unittest.TestCase):
    def call(self,**kw):return decide_tables(**dict(dict(unit_inventory=[0,1,2],atom_alphabet=list('ab'),groups=[[[[0,'a']]]]),**kw))
    def test_no_groups(self):self.assertEqual(self.call(groups=[])['witness']['full_completion_count'],120)
    def test_empty_group(self):self.assertEqual(self.call(groups=[[]])['status'],'IMPOSSIBLE')
    def test_empty_row(self):self.assertEqual(self.call(groups=[[[]]])['witness']['bindings'],[])
    def test_forced(self):self.assertEqual(self.call()['witness']['bindings'],[[0,'a']])
    def test_unit_conflict(self):self.assertEqual(self.call(groups=[[[[0,'a']]],[[[0,'b']]]])['status'],'IMPOSSIBLE')
    def test_code_ownership(self):self.assertEqual(self.call(groups=[[[[0,'a']]],[[[1,'a']]]])['status'],'IMPOSSIBLE')
    def test_base_conflict(self):self.assertEqual(self.call(base_bindings=[[0,'b']])['status'],'IMPOSSIBLE')
    def test_duplicates(self):self.assertEqual(self.call(groups=[[[[0,'a']],[[0,'a']]]])['witness']['chosen_input_row_indices'],[0])
    def test_capacity(self):self.assertEqual(self.call(atom_alphabet=['a'],max_codeword_length=1)['negative_certificate'],'ORIGINAL_COMMON_DOMAIN_CAPACITY')
    def test_original_large_capacity(self):
        a=[chr(0xe000+i) for i in range(242)];r=self.call(unit_inventory=list(range(37)),atom_alphabet=a,groups=[[[[0,a[0]],[1,a[1]]]]]);self.assertEqual(r['witness']['full_completion_count'],math.perm(58804,35))
    def test_node_censor(self):self.assertEqual(self.call(max_nodes=1)['stop_reason'],'NODE_CAP')
    def test_state_censor(self):self.assertEqual(self.call(max_states=1)['stop_reason'],'STATE_CAP')
    def test_invalid_row(self):
        with self.assertRaises(ValueError):self.call(groups=[[[[0,'a'],[1,'a']]]])
    def test_alternative_shared_solution(self):
        r=self.call(groups=[[[[0,'a']],[[0,'b']]],[[[0,'b'],[1,'a']]]]);self.assertEqual(r['witness']['bindings'],[[0,'b'],[1,'a']])

if __name__=='__main__':unittest.main()
