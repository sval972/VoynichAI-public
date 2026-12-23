import unittest
from src.corpus.supplied_context_lattice import build_lattice,source_projection_summary,match_literal_lattice,UNKNOWN
from src.statistics.answer_count_projection import project_string
def literal(v):return dict(kind='LETTER_OR_CHUNK',value=v)
SPACE=dict(kind='SPACE_OUTPUT',value='SPACE');REPEAT=dict(kind='CONTEXT_OPERATOR',value='REPEAT_PREVIOUS_CONSONANT')
def fold(s):return project_string(s,'LETTER_LITERAL_FOLD_V1')
class Tests(unittest.TestCase):
    def make(self,codes,key):return build_lattice(codes,key)
    def test_literal(self):self.assertEqual(source_projection_summary(self.make(['a'],{'a':[literal('SCH')]}),fold)['witness_projected_strings'],['sch'])
    def test_space_output(self):self.assertEqual(self.make(['s'],{'s':[SPACE]})['layers'][0]['arcs'][0]['output'],' ')
    def test_projected_space_epsilon(self):self.assertEqual(source_projection_summary(self.make(['s'],{'s':[SPACE]}),fold)['witness_projected_strings'],[''])
    def test_unknown_code(self):self.assertTrue(self.make(['x'],{})['any_reachable_unknown'])
    def test_no_source_casefold(self):self.assertTrue(self.make(['A'],{'a':[literal('B')]})['any_reachable_unknown'])
    def test_start_repeat(self):self.assertTrue(self.make([':'],{':':[REPEAT]})['any_reachable_unknown'])
    def test_known_repeat(self):self.assertEqual(source_projection_summary(self.make(['a',':'],{'a':[literal('T')],':':[REPEAT]}),fold)['witness_projected_strings'],['tt'])
    def test_ambiguous_dependency(self):
        l=self.make(['a',':'],{'a':[literal('H'),literal('K')],':':[REPEAT]});self.assertEqual(source_projection_summary(l,fold)['witness_projected_strings'],['hh','kk']);self.assertEqual(match_literal_lattice(l,'hk',fold)['matching_literal_paths'],0)
    def test_chunk_final_consonant(self):self.assertEqual(source_projection_summary(self.make(['a',':'],{'a':[literal('EN')],':':[REPEAT]}),fold)['witness_projected_strings'],['enn'])
    def test_vowel_context_opaque(self):self.assertTrue(self.make(['a',':'],{'a':[literal('A')],':':[REPEAT]})['any_reachable_unknown'])
    def test_space_context_opaque(self):self.assertTrue(self.make(['s',':'],{'s':[SPACE],':':[REPEAT]})['any_reachable_unknown'])
    def test_unknown_resets_memory(self):self.assertEqual(self.make(['a','u',':'],{'a':[literal('T')],':':[REPEAT]})['layers'][-1]['arcs'][0]['before'],UNKNOWN)
    def test_consecutive_repeat(self):self.assertEqual(source_projection_summary(self.make(['a',':',':'],{'a':[literal('B')],':':[REPEAT]}),fold)['witness_projected_strings'],['bbb'])
    def test_any_unknown_forces_abstain(self):self.assertEqual(match_literal_lattice(self.make(['a',':'],{'a':[literal('X'),SPACE],':':[REPEAT]}),'xx',fold)['status'],'ABSTAIN_PARTIAL')
    def test_duplicate_values_dedup_provenance(self):
        a=self.make(['a'],{'a':[literal('B'),literal('B')]})['layers'][0]['arcs'];self.assertEqual(len(a),1);self.assertEqual(a[0]['supplied_value_indices'],[0,1])
    def test_empty(self):self.assertEqual(match_literal_lattice(self.make([],{}),'',fold)['matching_literal_paths'],1)
    def test_wrong_target(self):self.assertEqual(match_literal_lattice(self.make(['a'],{'a':[literal('B')]}),'x',fold)['matching_literal_paths'],0)
    def test_multiple_strings_same_state(self):
        l=self.make(['a','b'],{'a':[literal('A'),literal('AB')],'b':[literal('B')]});self.assertEqual(source_projection_summary(l,fold)['projected_uniqueness'],'MULTIPLE')
if __name__=='__main__':unittest.main()
