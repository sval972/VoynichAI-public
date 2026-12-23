import unittest
from src.statistics.modular_chunk_necessity import constant_chunk_counts as f
from tools.E675_independent_modular import verify
from src.statistics.answer_count_projection import project_string,project_character,project_answer_line
class Tests(unittest.TestCase):
    def test_identity(self):self.assertEqual(f([[1,0],[0,1]],[[2],[3]],5)['modular_solution'],[[2],[3]])
    def test_duplicate_contradiction(self):self.assertEqual(f([[1],[1]],[[0],[1]],5)['status'],'MODULAR_RELAXATION_EXCLUDED')
    def test_null_output(self):
        self.assertEqual(f([[1]],[[0]],3)['modular_solution'],[[0]]);self.assertEqual(project_string(' \t\n','NONLAYOUT_LITERAL_V1'),'')
    def test_shared_values(self):
        self.assertEqual(f([[1,0],[0,1]],[[1],[1]],3)['status'],'MODULAR_RELAXATION_FEASIBLE');self.assertEqual(project_string('AÄÖÜßΣ*?','LETTER_LITERAL_FOLD_V1'),'aäöüßΣ')
    def test_multiple_outputs(self):
        verify([[1,0],[0,1]],[[1,2],[2,1]],3,f([[1,0],[0,1]],[[1,2],[2,1]],3))
        for v in ['NONLAYOUT_LITERAL_V1','LETTER_LITERAL_FOLD_V1']:self.assertEqual(project_string('AΣ'+' \tß*',v),project_string('AΣ',v)+project_string(' \tß*',v))
    def test_free_variables(self):verify([[1,1]],[[1]],5,f([[1,1]],[[1]],5))
    def test_prime_alias_not_integer_witness(self):self.assertEqual(f([[1]],[[8]],5)['modular_solution'],[[3]])
    def test_composite_rejected(self):
        with self.assertRaises(ValueError):f([[1]],[[1]],4)
    def test_negative_rejected(self):
        with self.assertRaises(ValueError):f([[-1]],[[1]],3)
    def test_bool_rejected(self):
        with self.assertRaises(ValueError):f([[True]],[[1]],3)
        with self.assertRaises(ValueError):project_character('AB','NONLAYOUT_LITERAL_V1')
    def test_ragged_rejected(self):
        with self.assertRaises(ValueError):f([[1],[1,2]],[[1],[1]],3)
    def test_zero_row_contradiction(self):verify([[0]],[[1]],3,f([[0]],[[1]],3))
    def test_pivot_order(self):verify([[0,1],[1,1]],[[1],[2]],5,f([[0,1],[1,1]],[[1],[2]],5))
    def test_stop_not_negative(self):self.assertEqual(f([[1]],[[1]],3,lambda:True)['status'],'CENSORED')
    def test_empty_output_alphabet(self):
        self.assertEqual(f([[1]], [[]],3)['modular_solution'],[[]]);row=dict(source_role='TRUTH_ONLY_DEVELOPMENT',raw_utf8_text='Ä\n',start_byte=7,end_byte=10,line_index=0);self.assertEqual(project_answer_line(row,'LETTER_LITERAL_FOLD_V1')['character_ledger'][0]['end_byte'],9)
    def test_contextual_repeat_breaks_constant_map(self):
        A=[[1,0,0],[0,1,0],[1,0,1],[0,1,1]];B=[[1,0],[0,1],[2,0],[0,2]];r=f(A,B,101);self.assertEqual(r['status'],'MODULAR_RELAXATION_EXCLUDED');verify(A,B,101,r)
if __name__=='__main__':unittest.main()
