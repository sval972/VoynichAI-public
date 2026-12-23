import unittest
from src.statistics.surface_word_assignment_adapter import extract_assignment,attach_assignment
class SurfaceAssignmentTests(unittest.TestCase):
    def test_alternative_route_identity(self):
        a=extract_assignment([[[0],'01']],{'0':'a','1':'b'},'FORWARD');self.assertEqual(attach_assignment(['2'],a,{'2':'ab'},'FORWARD'),[[[0],'2']])
    def test_reverse_atoms_not_spelling_characters(self):self.assertEqual(extract_assignment([[[0,1],'01']],{'0':'xy','1':'z'},'REVERSED_UNITS'),{'zxy':[0,1]})
    def test_plaintext_word_not_reversed_twice(self):
        a=extract_assignment([[[1,0],'01']],{'0':'a','1':'b'},'REVERSED_UNITS');self.assertEqual(attach_assignment(['2'],a,{'2':'ba'},'REVERSED_UNITS'),[[[1,0],'2']])
    def test_conflicting_visible_assignment_refused(self):
        with self.assertRaises(ValueError):extract_assignment([[[0],'0'],[[1],'1']],{'0':'a','1':'a'},'FORWARD')
    def test_missing_surface_refused(self):
        with self.assertRaises(ValueError):attach_assignment(['0'],{'b':[0]},{'0':'a'},'FORWARD')
    def test_bad_renderer_or_direction_refused(self):
        for renderer,direction in [({},'FORWARD'),({'0':'a'},'BACK')]:
            with self.assertRaises(ValueError):extract_assignment([[[0],'0']],renderer,direction)
    def test_input_units_preserved(self):
        word=[0,1];q=[[word,'0']];a=extract_assignment(q,{'0':'ab'},'FORWARD');a['ab'].append(2);self.assertEqual(word,[0,1])
if __name__=='__main__':unittest.main()
