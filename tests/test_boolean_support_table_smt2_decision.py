import unittest,math
from src.statistics.boolean_support_table_smt2_decision import decide_boolean_tables

class BooleanSupportTests(unittest.TestCase):
    def call(self,**kw):return decide_boolean_tables(**dict(dict(unit_inventory=[0,1,2],atom_alphabet=list('ab'),groups=[[[[0,'a']]],[[[1,'b']]]]),**kw))
    def test_positive(self):self.assertEqual(self.call()['status'],'POSSIBLE')
    def test_unit_conflict(self):self.assertEqual(self.call(groups=[[[[0,'a']]],[[[0,'b']]]])['status'],'IMPOSSIBLE')
    def test_code_owner(self):self.assertEqual(self.call(groups=[[[[0,'a']]],[[[1,'a']]]])['status'],'IMPOSSIBLE')
    def test_base(self):self.assertEqual(self.call(base_bindings=[[2,'a']])['status'],'IMPOSSIBLE')
    def test_empty_factor(self):self.assertEqual(self.call(groups=[[]])['status'],'IMPOSSIBLE')
    def test_empty_row(self):
        r=self.call(groups=[[[]]]);self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['witness']['bindings'],[]);self.assertEqual(r['witness']['full_completion_count'],120)
    def test_no_groups(self):self.assertEqual(self.call(groups=[])['witness']['full_completion_count'],120)
    def test_duplicate_rows(self):
        r=self.call(groups=[[[[0,'a']],[[0,'a']]]]);self.assertEqual(r['witness']['chosen_input_row_indices'],[0])
    def test_unused_original_capacity(self):
        a=[chr(0xe000+i) for i in range(242)];r=self.call(unit_inventory=list(range(37)),atom_alphabet=a,groups=[[[[0,a[0]]]]]);self.assertEqual(r['witness']['full_completion_count'],math.perm(58805,36))
    def test_capacity_negative(self):self.assertEqual(self.call(atom_alphabet=['a'],groups=[[[]]])['status'],'IMPOSSIBLE')
    def test_length_one(self):self.assertEqual(self.call(unit_inventory=[0,1],max_codeword_length=1)['status'],'POSSIBLE')
    def test_size_caps_not_negative(self):
        for kw in [dict(max_rows=1),dict(max_terms=1),dict(max_variables=1)]:self.assertEqual(self.call(**kw)['status'],'UNSUPPORTED_SCOPE')
    def test_malformed_refusal(self):
        for kw in [dict(groups=[[[[True,'a']]]]),dict(groups=[[[[0,'a'],[1,'a']]]]),dict(base_bindings=[[0,'a'],[0,'b']]),dict(max_codeword_length=3),dict(atom_alphabet=['a','a'])]:
            with self.assertRaises(ValueError):self.call(**kw)


    def test_tracked_core(self):
        r=self.call(groups=[[[[0,'a']]],[[[0,'b']]],[[]]]);self.assertEqual(r['status'],'IMPOSSIBLE');core=r['negative_core_group_indices'];self.assertTrue({0,1}<=set(core)<=set(range(3)))
    def test_base_core(self):
        from src.statistics.finite_support_table_bitset_decision import decide_tables
        s=dict(unit_inventory=[0,1,2],atom_alphabet=list('ab'),groups=[[[[0,'a']]],[[[1,'b']]]],base_bindings=[[2,'a']]);r=decide_boolean_tables(**s);core=r['negative_core_group_indices'];self.assertEqual(decide_tables(**dict(s,groups=[s['groups'][i] for i in core]))['status'],'IMPOSSIBLE')
    def test_identifier_safety(self):
        r=self.call(atom_alphabet=['\n',')'],groups=[[[[0,'\n']]],[[[1,')']]]]);self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(dict(r['witness']['bindings']),{0:'\n',1:')'});self.assertGreater(r['formula_bytes'],0)

if __name__=='__main__':unittest.main()
