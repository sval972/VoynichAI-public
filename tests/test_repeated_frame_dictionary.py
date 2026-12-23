import unittest
from src.statistics.repeated_frame_dictionary import enumerate_frames


class FrameTests(unittest.TestCase):
    def test_forward_multi_cp(self):
        r=enumerate_frames(['paper','piper'],'FORWARD',2)
        self.assertEqual(r['status'],'COMPLETE');self.assertEqual(r['solutions_found'],2)
        self.assertIn(dict(key=[[0,'p'],[1,'a'],[2,'i'],[3,'er']],words=['paper','piper']),r['solutions'])

    def test_reverse_units(self):
        r=enumerate_frames(['erpap','erpip'],'REVERSED_UNITS',2)
        self.assertEqual(r['solutions_found'],2)
        self.assertIn(dict(key=[[0,'p'],[1,'a'],[2,'i'],[3,'er']],words=['erpap','erpip']),r['solutions'])

    def test_global_collision(self):
        self.assertEqual(enumerate_frames(['mama','mima'],'FORWARD',1)['solutions_found'],0)

    def test_repeated_a_required(self):
        self.assertEqual(enumerate_frames(['abcd','abef'],'FORWARD',1)['local_rows'],[])

    def test_one_word_not_pair(self):
        self.assertEqual(enumerate_frames(['abac'],'FORWARD',1)['solutions_found'],0)

    def test_unicode_literal(self):
        r=enumerate_frames(['אבאד','אגאד'],'FORWARD',1)
        self.assertEqual(r['solutions_found'],2)

    def test_no_normalization(self):
        r=enumerate_frames(['a\u0301ba\u0301d','a\u0301ca\u0301d'],'FORWARD',2)
        self.assertIn(dict(key=[[0,'a\u0301'],[1,'b'],[2,'c'],[3,'d']],words=['a\u0301ba\u0301d','a\u0301ca\u0301d']),r['solutions'])

    def test_local_cap(self):
        self.assertEqual(enumerate_frames(['abac','adac'],'FORWARD',1,1)['status'],'CENSORED')

    def test_solution_cap_conservative(self):
        self.assertEqual(enumerate_frames(['abac','adac'],'FORWARD',1,max_solutions=2)['status'],'CENSORED')

    def test_empty_vocabulary_complete_zero(self):
        self.assertEqual(enumerate_frames([],'FORWARD')['status'],'COMPLETE')

    def test_dictionary_duplicate_set_domain(self):
        self.assertEqual(enumerate_frames(['abac','adac'],'FORWARD',1),enumerate_frames(['adac','abac','abac'],'FORWARD',1))

    def test_invalid_inputs(self):
        for kwargs in [dict(direction='AUTO'),dict(direction='FORWARD',max_expansion=0),dict(direction='FORWARD',max_local_rows=True)]:
            with self.assertRaises(ValueError):enumerate_frames(['abac'],**kwargs)
