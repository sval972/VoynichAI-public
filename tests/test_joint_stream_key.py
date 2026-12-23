import unittest,copy
from src.statistics.joint_stream_key import infer_stream_keys,segmentations
def lit(s):return dict(kind='LITERAL',text=s)
NULL=dict(kind='NULL');COPY=dict(kind='COPY')
def solve(units,domains,words,**kw):return infer_stream_keys(list(units),domains,words,{'A','B'},**kw)
def two():return {u:[lit('A'),lit('B')] for u in 'ab'}
class Tests(unittest.TestCase):
    def test_planted_shifted_gap(self):
        r=solve('abbab',two(),['AB','ABB'],literal_values_distinct=True,gap_positions=[1]);self.assertEqual(r['compatible_observed_maps'],1);self.assertEqual(r['compatible_keys'][0]['projected_text'],'ABBAB');self.assertEqual(r['aligned_compatible_maps'],0)
    def test_true_gap_comparator(self):self.assertEqual(solve('abbab',two(),['AB','ABB'],literal_values_distinct=True,gap_positions=[3])['aligned_compatible_maps'],1)
    def test_gap_invariance(self):
        a=solve('abbab',two(),['AB','ABB'],literal_values_distinct=True,gap_positions=[1]);b=solve('abbab',two(),['AB','ABB'],literal_values_distinct=True,gap_positions=[3]);self.assertEqual([r['assignment_indices'] for r in a['compatible_keys']],[r['assignment_indices'] for r in b['compatible_keys']])
    def test_prefix_word(self):self.assertEqual(solve('a',{'a':[lit('AB')]},['A','AB'])['compatible_observed_maps'],1)
    def test_segmentation_count(self):self.assertEqual(segmentations('AAA',['A','AA'])['count'],3)
    def test_inside_chunk_boundaries(self):self.assertEqual(solve('a',{'a':[lit('AB')]},['A','B'])['compatible_keys'][0]['segmentation']['boundary_witnesses'],[[1,2]])
    def test_null_preserves_memory(self):self.assertEqual(solve('acb',{'a':[lit('A')],'c':[NULL],'b':[COPY]},['AA'])['compatible_keys'][0]['projected_text'],'AA')
    def test_copy_first(self):self.assertEqual(solve('a',{'a':[COPY]},['A'])['compatible_observed_maps'],0)
    def test_all_null(self):self.assertEqual(solve('a',{'a':[NULL]},['A'])['reading_status'],'NO_READING')
    def test_collisions_allowed(self):self.assertEqual(solve('ab',{'a':[lit('A')],'b':[lit('A')]},['AA'])['compatible_observed_maps'],1)
    def test_literal_distinct(self):self.assertEqual(solve('ab',{'a':[lit('A')],'b':[lit('A')]},['AA'],literal_values_distinct=True)['compatible_observed_maps'],0)
    def test_common_key_required(self):self.assertEqual(solve('aa',{'a':[lit('A'),lit('B')]},['AB'])['compatible_observed_maps'],0)
    def test_multiple_keys_one_text(self):
        r=solve('ab',{'a':[NULL,lit('AB')],'b':[NULL,lit('AB')]},['AB'],literal_values_distinct=True);self.assertEqual(r['compatible_observed_maps'],2);self.assertEqual(r['distinct_projected_strings'],1)
    def test_multiple_texts(self):self.assertEqual(solve('a',{'a':[lit('A'),lit('B')]},['A','B'])['distinct_projected_strings'],2)
    def test_unused_domain_rejected(self):
        with self.assertRaises(ValueError):solve('a',two(),['A'])
    def test_missing_domain_rejected(self):
        with self.assertRaises(ValueError):solve('ab',{'a':[lit('A')]},['A'])
    def test_duplicate_action_rejected(self):
        with self.assertRaises(ValueError):solve('a',{'a':[lit('A'),lit('A')]},['A'])
    def test_empty_literal_rejected(self):
        with self.assertRaises(ValueError):solve('a',{'a':[lit('')]},['A'])
    def test_duplicate_word_rejected(self):
        with self.assertRaises(ValueError):solve('a',{'a':[lit('A')]},['A','A'])
    def test_empty_dictionary(self):self.assertEqual(solve('a',{'a':[lit('A')]},[])['compatible_observed_maps'],0)
    def test_word_string_rejected(self):
        with self.assertRaises(ValueError):solve('a',{'a':[lit('A')]},'A')
    def test_implicit_unit_string_rejected(self):
        with self.assertRaises(ValueError):infer_stream_keys('a',{'a':[lit('A')]},['A'],{'A'})
    def test_bad_gap_zero(self):
        with self.assertRaises(ValueError):solve('ab',two(),['A'],gap_positions=[0])
    def test_unsorted_gaps(self):
        with self.assertRaises(ValueError):solve('aba',two(),['A'],gap_positions=[2,1])
    def test_node_censor(self):
        r=solve('a',{'a':[lit('A'),lit('B')]},['A','B'],max_nodes=1);self.assertEqual(r['status'],'CENSORED_NODE_LIMIT');self.assertEqual(r['key_status'],'UNRESOLVED_CENSORED')
    def test_censor_after_found_key(self):
        r=solve('a',{'a':[lit('A'),lit('B')]},['A','B'],max_nodes=2);self.assertEqual(r['compatible_observed_maps'],1);self.assertEqual(r['key_status'],'UNRESOLVED_CENSORED')
    def test_unicode_inside_chunk(self):self.assertEqual(infer_stream_keys(['U1'],{'U1':[lit('λμ')]},['λ','μ'],{'λ','μ'})['compatible_keys'][0]['segmentation']['count'],1)
    def test_dictionary_order(self):self.assertEqual(solve('a',{'a':[lit('AB')]},['AB','A'])['compatible_keys'],solve('a',{'a':[lit('AB')]},['A','AB'])['compatible_keys'])
    def test_domain_order(self):
        a=solve('a',{'a':[lit('A'),lit('B')]},['A','B']);b=solve('a',{'a':[lit('B'),lit('A')]},['A','B']);self.assertEqual({r['projected_text'] for r in a['compatible_keys']},{r['projected_text'] for r in b['compatible_keys']})
    def test_immutable(self):
        d=two();old=copy.deepcopy(d);solve('abbab',d,['AB','ABB'],literal_values_distinct=True);self.assertEqual(d,old)
    def test_missing_word_false_exclusion(self):self.assertEqual(solve('abbab',two(),['AB'],literal_values_distinct=True)['compatible_observed_maps'],0)
    def test_wrong_dictionary_false_unique(self):self.assertEqual(solve('abbab',two(),['BA','BAA'],literal_values_distinct=True)['compatible_keys'][0]['observed_key']['a'],lit('B'))
    def test_empty_gap_group_not_silently_dropped(self):self.assertEqual(solve('ab',{'a':[lit('A')],'b':[NULL]},['A'],gap_positions=[1])['aligned_compatible_maps'],0)
    def test_copy_eligibility(self):self.assertEqual(infer_stream_keys(['a','b'],{'a':[lit('A')],'b':[COPY]},['AA'],{'B'})['compatible_observed_maps'],0)
    def test_ten_positions(self):self.assertEqual(solve('aaaaaaaaaa',{'a':[lit('A')]},['AA'])['compatible_keys'][0]['segmentation']['count'],1)
    def test_copy_vs_literal_key_distinction(self):
        r=solve('ab',{'a':[lit('A')],'b':[COPY,lit('A')]},['AA']);self.assertEqual(r['compatible_observed_maps'],2);self.assertEqual(r['distinct_projected_strings'],1)
    def test_ambiguous_segmentation(self):self.assertEqual(solve('a',{'a':[lit('AB')]},['A','B','AB'])['compatible_keys'][0]['segmentation']['count'],2)
    def test_empty_text_segmentation(self):self.assertEqual(segmentations('',['A'])['count'],0)
