import unittest,copy
from src.corpus.constructed_stream_control import construct_control
from tools.E692_exhaustive_stream_oracle import decoded
def book(alphabet):return {**{'LIT:'+c:'U'+str(i) for i,c in enumerate(alphabet)},'NULL':'UN','COPY':'UC'}
def control(words,mode='LITERAL_NULL_COPY',hidden=('A','B'),alphabet=('A','B')):return construct_control(words,list(alphabet),book(alphabet),mode,list(hidden))
def roundtrip(request,truth):return decoded(request['units'],request['domains'],truth['teacher_assignment_indices'],set(request['eligible']),request['gap_positions'])['text']
class Tests(unittest.TestCase):
    def test_literal_roundtrip(self):
        q,t=control(['AB','BA'],'LITERAL_ONLY');self.assertEqual(roundtrip(q,t),'ABBA')
    def test_null_roundtrip(self):
        q,t=control(['ABBA'],'LITERAL_NULL');self.assertEqual(roundtrip(q,t),'ABBA');self.assertEqual(t['inserted_nulls'],1)
    def test_copy_roundtrip(self):
        q,t=control(['AABB']);self.assertEqual(roundtrip(q,t),'AABB');self.assertEqual(t['copy_occurrences'],2)
    def test_copy_crosses_word_cut(self):
        q,t=control(['A','AB']);self.assertEqual(t['copy_occurrences'],1);self.assertEqual(t['original_word_boundaries'],[1,3])
    def test_null_preserves_for_next_copy(self):
        q,t=control(['AAAAA']);self.assertEqual(roundtrip(q,t),'AAAAA');self.assertEqual(t['copy_occurrences'],4)
    def test_null_at_end_retained(self):
        q,t=control(['ABBA'],'LITERAL_NULL');self.assertEqual(q['units'][-1],'UN');self.assertIsNone(t['encoding_steps'][-1]['source_character_index'])
    def test_unobserved_plain_values_not_removed(self):
        q,t=control(['A'],'LITERAL_ONLY',('A','B','C'),('A','B','C'));self.assertEqual([a['text'] for a in q['domains']['U0']],['A','B','C']);self.assertEqual(set(q['domains']),{'U0'})
    def test_oracle_anchor_singleton(self):
        q,t=control(['AB'],'LITERAL_ONLY',('A',));self.assertEqual(q['domains']['U1'],[dict(kind='LITERAL',text='B')])
    def test_known_values_excluded_from_unknown_pool(self):
        q,t=control(['AB'],'LITERAL_NULL',('A',));self.assertNotIn(dict(kind='LITERAL',text='B'),q['domains']['U0'])
    def test_zero_withheld_simple(self):
        q,t=control(['AB'],'LITERAL_ONLY',());self.assertTrue(all(len(v)==1 for v in q['domains'].values()))
    def test_special_roles_still_unknown(self):
        q,t=control(['AAAAA'],'LITERAL_NULL_COPY',());self.assertEqual(q['domains']['UC'],[dict(kind='NULL'),dict(kind='COPY')]);self.assertEqual(q['domains']['UN'],q['domains']['UC'])
    def test_request_has_no_truth_fields(self):
        q,t=control(['ABBA']);self.assertEqual(set(q),{'units','domains','eligible','literal_values_distinct','gap_positions'})
    def test_mechanical_gaps(self):
        q,t=control(['ABABABABAB'],'LITERAL_NULL');self.assertEqual(q['gap_positions'],list(range(3,len(q['units']),3)))
    def test_unseen_letter(self):
        with self.assertRaises(ValueError):control(['C'])
    def test_colliding_codebook(self):
        b=book('AB');b['NULL']=b['COPY']
        with self.assertRaises(ValueError):construct_control(['A'],list('AB'),b,'LITERAL_ONLY',[])
    def test_empty_word(self):
        with self.assertRaises(ValueError):control([''])
    def test_bad_mode(self):
        with self.assertRaises(ValueError):control(['A'],'OTHER')
    def test_immutable(self):
        words=['AABB'];alphabet=list('AB');b=book(alphabet);hidden=list('AB');old=copy.deepcopy((words,alphabet,b,hidden));construct_control(words,alphabet,b,'LITERAL_NULL_COPY',hidden);self.assertEqual((words,alphabet,b,hidden),old)
    def test_zero_copy_is_explicit(self):
        q,t=control(['ABAB']);self.assertEqual(t['copy_occurrences'],0);self.assertNotIn('UC',q['domains'])
    def test_unicode_source(self):
        q,t=control(['اب','با'],'LITERAL_NULL_COPY',('ا','ب'),('ا','ب'));self.assertEqual(roundtrip(q,t),'اببا')
