import unittest,math
from src.statistics.query_key_enumeration import enumerate_query_keys

class QueryKeyEnumerationTests(unittest.TestCase):
    def call(self,**kw):return enumerate_query_keys(**dict(dict(unit_inventory=[0,1,2],atom_alphabet=list('ab'),queries=[[[0,1],'ab']]),**kw))
    def test_empty(self):
        r=self.call(queries=[]);self.assertEqual(r['bindings'],[[]]);self.assertEqual(r['unrestricted_full_completion_count'],120)
    def test_literal_pair(self):self.assertEqual(self.call()['bindings'],[[[0,'a'],[1,'b']]])
    def test_repeats(self):self.assertEqual(self.call(queries=[[[0,0],'aa']])['bindings'],[[[0,'a']]])
    def test_injection(self):self.assertEqual(self.call(queries=[[[0,1],'aa']])['ordinary_answer'],'IMPOSSIBLE')
    def test_conflict(self):self.assertEqual(self.call(queries=[[[0],'a'],[[0],'b']])['partial_keys'],0)
    def test_two_cuts(self):self.assertEqual(self.call(queries=[[[0,1],'aab']])['partial_keys'],2)
    def test_duplicate_equations(self):self.assertEqual(self.call(queries=[[[0,1],'ab'],[[0,1],'ab']])['partial_keys'],1)
    def test_global_join(self):self.assertEqual(self.call(queries=[[[0,1],'aab'],[[1,0],'baa']])['bindings'],[[[0,'aa'],[1,'b']]])
    def test_capacity(self):self.assertEqual(self.call(atom_alphabet=['a'],max_codeword_length=1,queries=[])['ordinary_answer'],'IMPOSSIBLE')
    def test_key_cap(self):
        r=self.call(queries=[[[0,1],'aab']],max_keys=1);self.assertFalse(r['enumeration_complete']);self.assertEqual(r['stop_reason'],'KEY_CAP');self.assertIsNone(r['unrestricted_full_completion_count'])
    def test_node_cap(self):
        r=self.call(max_nodes=1);self.assertEqual(r['ordinary_answer'],'UNKNOWN_CENSORED');self.assertEqual(r['stop_reason'],'NODE_CAP')
    def test_large_original_capacity(self):
        a=[chr(0xe000+i) for i in range(242)];r=self.call(atom_alphabet=a,unit_inventory=list(range(37)),queries=[[[0,1],a[0]+a[1]]]);self.assertEqual(r['unrestricted_full_completion_count'],math.perm(58804,35))
    def test_invalid(self):
        for kw in [dict(queries=[[[True],'a']]),dict(queries=[[[0],'x']]),dict(max_codeword_length=3),dict(max_seconds=0)]:
            with self.assertRaises(ValueError):self.call(**kw)
    def test_length_one(self):self.assertEqual(self.call(unit_inventory=[0,1],max_codeword_length=1)['unrestricted_full_completion_count'],1)

if __name__=='__main__':unittest.main()
