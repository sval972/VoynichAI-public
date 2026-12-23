import unittest
from src.statistics.positive_option_capacity_adapter import option_signature,reduce_options,transport_options
class OptionAdapterTests(unittest.TestCase):
    def spec(self,alphabet=None,groups=None):return dict(plaintext_words=[[0],[1],[2]],observed_option_groups=[['0','1']] if groups is None else groups,unit_inventory=[0,1,2],atom_alphabet=list('01') if alphabet is None else alphabet,max_codeword_length=2)
    def witness(self):return dict(bindings=[[0,'0']],unassigned_units=[1,2],full_completion_count=20,certain_option_lexical_witness_indices=[[[0,0]]])
    def test_names_and_unused_capacity_not_in_signature(self):
        a=self.spec();b=self.spec(['a','b','c'],[['a','b']]);self.assertEqual(option_signature(a)['sha256'],option_signature(b)['sha256']);self.assertNotEqual(option_signature(a)['original_domain'],option_signature(b)['original_domain'])
    def test_group_boundaries_preserved(self):self.assertNotEqual(option_signature(self.spec(groups=[['0','1']]))['sha256'],option_signature(self.spec(groups=[['0'],['1']]))['sha256'])
    def test_dictionary_order_preserved(self):
        a=self.spec();b=self.spec();b['plaintext_words'].reverse();self.assertNotEqual(option_signature(a)['sha256'],option_signature(b)['sha256'])
    def test_queries_part_of_signature(self):self.assertNotEqual(option_signature(self.spec(),[([0],'0')])['sha256'],option_signature(self.spec(),[([1],'0')])['sha256'])
    def test_original_counts_recomputed(self):
        r=transport_options(self.witness(),self.spec(),self.spec(['a','b','c'],[['a','b']]),[([0],'0')]);self.assertEqual(r['full_completion_count'],110);self.assertEqual(r['source_completion_count'],20);self.assertEqual(r['transported_queries'],[[[0],'a']])
    def test_unobserved_nuisance_binding_refused(self):
        w=self.witness();w.update(bindings=[[0,'0'],[2,'2']],unassigned_units=[1],full_completion_count=10)
        with self.assertRaises(ValueError):transport_options(w,self.spec(list('012')),self.spec(list('012')))
    def test_original_capacity_not_repaired(self):
        a=self.spec(['0'],[['0']]);self.assertIsNone(option_signature(a));self.assertEqual(reduce_options(a)['status'],'ORIGINAL_CAPACITY_IMPOSSIBLE')
    def test_empty_observation_family_transport(self):
        w=dict(bindings=[],unassigned_units=[0,1,2],full_completion_count=120,certain_option_lexical_witness_indices=[]);r=transport_options(w,self.spec(groups=[]),self.spec(list('012'),[]));self.assertEqual(r['full_completion_count'],1320)
if __name__=='__main__':unittest.main()
