import unittest
from src.statistics.partial_inverse_code_families import infer_families
from src.statistics.partial_family_reading_queries import reading_query

U = [0,1,2]
A = ['0','1']

def cover(words, raws, **kw):
    return infer_families(words, raws, U, A, **kw)

def query(r, q, **kw):
    return reading_query(r, U, A, q, **kw)

class Cases(unittest.TestCase):
    def test_extension_adds_unbound_reading(self):
        r = cover([[0],[1],[2],[0,2]], ['0','01','1'])
        r['families'] = [f for f in r['families'] if f['bindings'] == [[0,'0'],[2,'1']]]
        r['status'] = 'CENSORED'  # A restricted sound subcover, not a complete one.
        self.assertEqual(query(r, [([1],'01')])['status'], 'POSSIBLE')
    def test_joint_not_marginals(self):
        r = cover([[0],[1]], ['0','1'])
        self.assertEqual(query(r, [([0],'0')])['status'], 'POSSIBLE')
        self.assertEqual(query(r, [([0],'1')])['status'], 'POSSIBLE')
        self.assertEqual(query(r, [([0],'0'),([0],'1')])['status'], 'IMPOSSIBLE')
    def test_joint_compatible(self):
        r = cover([[0],[1]], ['0','1'])
        self.assertEqual(query(r, [([0],'0'),([1],'1')])['status'], 'POSSIBLE')
    def test_injective_same_value_refusal(self):
        r = cover([[0],[1]], ['0'])
        self.assertEqual(query(r, [([0],'0'),([1],'0')])['status'], 'IMPOSSIBLE')
    def test_empty_evidence_empty_query(self):
        r = cover([], [])
        q = query(r, [])
        self.assertEqual(q['status'], 'POSSIBLE')
        self.assertEqual(q['witness']['full_completion_count'], 120)
    def test_zero_cover_empty_query(self):
        self.assertEqual(query(cover([], ['0']), [])['status'], 'IMPOSSIBLE')
    def test_local_cap_unknown(self):
        r = cover([[0],[1]], ['0','1'])
        self.assertEqual(query(r, [([0],'0')], max_local_nodes=1)['status'], 'UNKNOWN_CENSORED')
    def test_positive_even_solution_cap(self):
        r = cover([[0]], ['0'])
        q = query(r, [([0],'0')], max_local_solutions=1)
        self.assertEqual(q['status'], 'POSSIBLE')
        self.assertTrue(q['incomplete_cover_or_local_search'])
    def test_incomplete_cover_no_false_negative(self):
        r = cover([[0]], ['0'], max_states=1)
        self.assertEqual(query(r, [([0],'0')])['status'], 'UNKNOWN_CENSORED')
    def test_family_call_cap(self):
        r = cover([[0],[1]], ['0','1'])
        self.assertEqual(query(r, [([0],'1')], max_family_calls=1)['status'], 'UNKNOWN_CENSORED')
    def test_altered_domain_refused(self):
        with self.assertRaises(ValueError):reading_query(cover([],[]), U, A, [], max_codeword_length=1)
    def test_missing_word_not_added(self):
        with self.assertRaises(ValueError):query(cover([[0]],['0']), [([1],'0')])
    def test_unsound_family_refused(self):
        r = cover([[0]], ['0'])
        r['families'][0]['bindings'] = [[0,'1']]
        with self.assertRaises(ValueError):query(r, [])
    def test_opaque_relabeling(self):
        words = [[11],[29]]
        r = infer_families(words, ['0','1'], [11,29,7], A)
        self.assertEqual(reading_query(r,[11,29,7],A,[(words[0],'0'),(words[0],'1')])['status'],'IMPOSSIBLE')

if __name__ == '__main__':unittest.main()
