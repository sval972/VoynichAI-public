import unittest
from src.statistics.oracle_lexical_information import lexical_information as f,make_information_case as make
def row(i,us,refs):return dict(word_id=i,units=us,source_sequence_indices=refs)
class Tests(unittest.TestCase):
    def test_type_not_occurrence_budget(self):
        d=f([row(0,[0],[20,21]),row(1,[1],[22])],{20:'aa',21:'aa',22:'b'},['b']);self.assertEqual(d['missing_type_budget'],1);self.assertEqual(d['outside_occurrences'],2)
    def test_alias_types_separate(self):
        d=f([row(0,[0],[20]),row(1,[1,1],[21])],{20:'aa',21:'aa'},[]);self.assertEqual(d['missing_type_budget'],2)
    def test_inconsistent_source(self):
        with self.assertRaises(ValueError):f([row(0,[0],[20,21])],{20:'a',21:'b'},['a'])
    def test_duplicate_ref(self):
        with self.assertRaises(ValueError):f([row(0,[0],[20]),row(1,[1],[20])],{20:'a'},['a'])
    def test_original_ids(self):
        with self.assertRaises(ValueError):f([row(2,[0],[20])],{20:'a'},['a'])
    def test_complement(self):
        d=f([row(0,[0],[20]),row(1,[1],[21])],{20:'a',21:'b'},['a']);self.assertEqual(d['in_resource_word_ids'],[0]);self.assertEqual(d['outside_word_ids'],[1])
    def test_outside_retained(self):
        d=f([row(0,[0],[20])],{20:'a'},[]);self.assertEqual(d['oracle_rows_AUDIT_ONLY'][0]['plaintext_word_AUDIT_ONLY'],'a')
    def test_pack_omits_labels_and_preserves_inventory(self):
        d=f([row(0,[0],[20]),row(1,[1],[21])],{20:'a',21:'b'},['a'])
        base=dict(case_id='T',control_id='C',seed_clues=4,seed_bindings=[],unit_inventory=[0,1,2],alphabet=['a','b'],max_expansion=2,dictionary_path='resource',learning_path='learning',learning_word_types=2)
        count=make(base,'COUNT_ONLY',d);mask=make(base,'MEMBERSHIP_ORACLE',d)
        self.assertEqual(count['omission_budget'],1);self.assertEqual(count['lexical_constraint_word_ids'],[0,1]);self.assertEqual(mask['lexically_unconstrained_word_ids'],[1]);self.assertEqual(mask['unit_inventory'],[0,1,2]);self.assertNotIn('oracle_rows_AUDIT_ONLY',count)
if __name__=='__main__':unittest.main()

