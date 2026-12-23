import unittest,math
from src.statistics.positive_encoder_alphabet_reduction import reduce_alphabet,canonical_signature,transport_witness
def model(alphabet=list('0123'),raw=['0'],words=[[0]],units=[0,1,2],length=2):
    return dict(plaintext_words=words,observed_occurrences=raw,unit_inventory=units,atom_alphabet=alphabet,max_codeword_length=length)
def pair():
    a=model(alphabet=list('01'),raw=['01','0'],words=[[0],[1],[2]])
    b=model(alphabet=['α','β','γ'],raw=['αβ','α'],words=[[0],[1],[2]])
    w=dict(bindings=[[0,'0'],[1,'01']],unassigned_units=[2],full_completion_count=4,certain_lexical_witness_indices=[[0],[1]])
    return a,b,w
class Cases(unittest.TestCase):
    def test_original_capacity_failure_not_repaired(self):self.assertEqual(reduce_alphabet(model(alphabet=['0'],length=1))['status'],'ORIGINAL_CAPACITY_IMPOSSIBLE')
    def test_observed_only_capacity_trap_avoided(self):
        r=reduce_alphabet(model(alphabet=['0','1'],units=[0,1],length=1));self.assertEqual(r['auxiliary_model']['atom_alphabet'],['0','1']);self.assertEqual(r['auxiliary_domain'],2)
    def test_reduction_keeps_enough_distinct_code_values(self):
        r=reduce_alphabet(model());self.assertEqual((r['original_domain'],r['auxiliary_domain']),(20,6));self.assertEqual(r['auxiliary_model']['atom_alphabet'],['0','1'])
    def test_every_observed_symbol_retained(self):self.assertEqual(reduce_alphabet(model(raw=['02']))['auxiliary_model']['atom_alphabet'],['0','2'])
    def test_unary_auxiliary_is_existence_not_UD(self):
        r=reduce_alphabet(model(alphabet=list('ABCDEFGH'),raw=['A'],length=5));self.assertEqual((r['original_domain'],r['auxiliary_domain']),(37448,5));self.assertEqual(r['auxiliary_model']['atom_alphabet'],['A'])
    def test_global_decodability_restriction_refused(self):
        a=model();a['require_unique_decodability']=True
        with self.assertRaises(ValueError):reduce_alphabet(a)
    def test_per_unit_domains_refused(self):
        a=model();a['per_unit_domains']={0:['0']}
        with self.assertRaises(ValueError):reduce_alphabet(a)
    def test_empty_observation_prior_reduced_safely(self):
        r=reduce_alphabet(model(raw=[],words=[]));self.assertEqual(r['auxiliary_domain'],6)
    def test_bijective_atom_rename_signature(self):
        a,b,_=pair();self.assertEqual(canonical_signature(a)['payload'],canonical_signature(b)['payload'])
    def test_repeated_atom_pattern_not_equated(self):
        a,b,_=pair();b['observed_occurrences']=['αα','α'];self.assertNotEqual(canonical_signature(a)['payload'],canonical_signature(b)['payload'])
    def test_vocabulary_change_not_equated(self):
        a,b,_=pair();b['plaintext_words'].append([0,1]);self.assertNotEqual(canonical_signature(a)['payload'],canonical_signature(b)['payload'])
    def test_transport_counts_true_target_domain(self):
        a,b,w=pair();r=transport_witness(w,a,b);self.assertEqual(r['bindings'],[[0,'α'],[1,'αβ']]);self.assertEqual((r['source_completion_count'],r['full_completion_count']),(4,10))
    def test_shared_queries_transport(self):
        a,b,w=pair();r=transport_witness(w,a,b,queries=[([1],'01'),([0],'0')]);self.assertEqual(r['transported_queries'],[[[1],'αβ'],[[0],'α']])
    def test_unobserved_binding_cannot_be_guessed(self):
        a=model(alphabet=list('01'),raw=['0'],words=[[0],[1]],units=[0,1]);b=model(alphabet=list('ab'),raw=['a'],words=[[0],[1]],units=[0,1]);w=dict(bindings=[[0,'0'],[1,'1']],unassigned_units=[],full_completion_count=1,certain_lexical_witness_indices=[[0]])
        with self.assertRaises(ValueError):transport_witness(w,a,b)
    def test_injective_witness_required(self):
        a,b,w=pair();w['bindings']=[[0,'0'],[1,'0']]
        with self.assertRaises(ValueError):transport_witness(w,a,b)
    def test_original_completion_count_not_silently_replaced(self):
        a,b,w=pair();w['full_completion_count']=99
        with self.assertRaises(ValueError):transport_witness(w,a,b)
    def test_duplicate_inventory_refused(self):
        with self.assertRaises(ValueError):reduce_alphabet(model(units=[0,1,1]))
    def test_raw_outside_declared_alphabet_refused(self):
        with self.assertRaises(ValueError):reduce_alphabet(model(raw=['X']))
    def test_surrogate_atom_refused(self):
        with self.assertRaises(ValueError):reduce_alphabet(model(alphabet=['\ud800']))
    def test_empty_prior_transported_counts_not_equated(self):
        a=model(alphabet=list('01'),raw=[],words=[]);b=model(alphabet=list('xyz'),raw=[],words=[]);w=dict(bindings=[],unassigned_units=[0,1,2],full_completion_count=120,certain_lexical_witness_indices=[]);self.assertEqual(transport_witness(w,a,b)['full_completion_count'],1320)
    def test_unbound_query_refused(self):
        a,b,w=pair()
        with self.assertRaises(ValueError):transport_witness(w,a,b,queries=[([2],'01')])
    def test_original_payload_preserved(self):
        a=model();r=reduce_alphabet(a);self.assertEqual(a['atom_alphabet'],list('0123'));self.assertEqual(r['auxiliary_model']['plaintext_words'],a['plaintext_words']);r['auxiliary_model']['plaintext_words'].append([1]);self.assertEqual(a['plaintext_words'],[[0]])
if __name__=='__main__':unittest.main()
