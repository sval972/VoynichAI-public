import unittest,copy
from pathlib import Path
from tests.test_complete_block_readiness import row
from src.corpus.source_sound_lexer import parse_tables,SoundLexer
from src.corpus.annotation_consistency_input import prepare_block

class TestAnnotationConsistencyInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=Path(__file__).resolve().parents[1]/'literature/raw/E729/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea/vidyut-lipi/src/autogen_schemes.rs';cls.lexer=SoundLexer(parse_tables(p.read_text(encoding='utf8')))
    def prepare(self,rows):return prepare_block(rows,self.lexer,dict(pair_ids=[r['pair_id'] for r in rows],disposition='OLD_UNCHANGED_GATE'))
    def test_unflagged_identity(self):self.assertEqual(self.prepare([row()])['quality_stratum'],'ALL_COMPLETE_UNFLAGGED')
    def test_flag_retained(self):
        r=row();r['status']='COMPLETE_RECONSTRUCTION_KEY_PRESENT';a=self.prepare([r]);self.assertEqual(a['quality_stratum'],'COMPLETE_FLAG_PRESENT');self.assertEqual(a['pair_statuses'],[r['status']]);self.assertEqual(a['old_E731_disposition'],'OLD_UNCHANGED_GATE')
    def test_incomplete_not_admitted(self):
        r=row();r['status']='INCOMPLETE';self.assertEqual(self.prepare([r])['disposition'],'NOT_RUN_INCOMPLETE')
    def test_layer_mismatch_separate(self):
        r=row();r['source_layer_agreement']='DIFFERENT';a=self.prepare([r]);self.assertEqual(a['source_layer_stratum'],'MISMATCH');self.assertEqual(a['disposition'],'READY')
    def test_unknown_input(self):self.assertEqual(self.prepare([row(source='🙂')])['disposition'],'NOT_RUN_INPUT_CONVERSION')
    def test_unknown_target(self):self.assertEqual(self.prepare([row(target='🙂')])['disposition'],'NOT_RUN_TARGET_CONVERSION')
    def test_empty_not_repaired(self):self.assertEqual(self.prepare([row(source='')])['disposition'],'NOT_RUN_EMPTY')
    def test_component_boundaries(self):
        r=row(target='ai');r['child_unsandhied_values']=['a','i'];a=self.prepare([r]);self.assertEqual(a['words'],['a','i']);self.assertEqual(a['target'],'E');self.assertFalse(a['identity'])
    def test_old_record_unchanged(self):
        rr=[row()];old=dict(pair_ids=['0'],disposition='READY_IDENTITY');original=copy.deepcopy((rr,old));prepare_block(rr,self.lexer,old);self.assertEqual((rr,old),original)
    def test_unknown_status(self):
        r=row();r['status']='INFERRED_TRUTH'
        with self.assertRaises(ValueError):self.prepare([r])
    def test_old_population_mismatch(self):
        with self.assertRaises(ValueError):prepare_block([row()],self.lexer,dict(pair_ids=['WRONG'],disposition='OLD'))
    def test_protected_rejected(self):
        r=row();r['role']='FINAL'
        with self.assertRaises(ValueError):self.prepare([r])

if __name__=='__main__':unittest.main()
