import unittest,copy
from src.statistics.fixed_key_word_readings import fixed_key_readings as read
def model():return dict(unit_inventory=[0,1],atom_alphabet=['a','b'],plaintext_words=[[0,1],[1,0],[0]],observed_option_groups=[['aaa','a']],max_codeword_length=2)
class ReadingTests(unittest.TestCase):
    def test_nonud_word_collision_preserved(self):self.assertEqual(read(model(),[[0,'a'],[1,'aa']])['readings_by_group'],[[[0,0],[0,1],[1,2]]])
    def test_identity_preserves_any_supported_raw(self):self.assertEqual(read(model(),[[0,'a'],[1,'aa']],[[0,2]])['readings_by_group'],[[[1,2]]])
    def test_absent_word_is_key_incompatible_only(self):
        s=model();s['observed_option_groups']=[['b']];self.assertEqual(read(s,[[0,'a'],[1,'aa']])['status'],'FIXED_KEY_INCOMPATIBLE')
    def test_incomplete_key_rejected(self):
        with self.assertRaises(ValueError):read(model(),[[0,'a']])
    def test_noninjective_key_rejected(self):
        with self.assertRaises(ValueError):read(model(),[[0,'a'],[1,'a']])
    def test_duplicate_key_unit_rejected(self):
        with self.assertRaises(ValueError):read(model(),[[0,'a'],[0,'b'],[1,'aa']])
    def test_hint_bounds_rejected(self):
        with self.assertRaises(ValueError):read(model(),[[0,'a'],[1,'aa']],[[0,3]])
    def test_unused_unit_padding_does_not_change_bound_word(self):
        s=model();s['plaintext_words']=[[0]];s['observed_option_groups']=[['a']];self.assertEqual(read(s,[[0,'a'],[1,'b']]),read(s,[[0,'a'],[1,'aa']]))
    def test_duplicate_raw_indices_preserved(self):
        s=model();s['observed_option_groups']=[['a','a']];self.assertEqual(read(s,[[0,'a'],[1,'aa']],[[0,2]])['candidate_raw_indices_by_group'],[2])
    def test_no_input_changes(self):
        s=model();before=copy.deepcopy(s);read(s,[[0,'a'],[1,'aa']]);self.assertEqual(s,before)
