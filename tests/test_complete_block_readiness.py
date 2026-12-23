import unittest,copy
from pathlib import Path
from src.corpus.source_sound_lexer import parse_tables,SoundLexer
from src.corpus.complete_block_readiness import assess_block

def row(i=0,source='a',target='a'):
    return dict(case=0,block_ordinal=1,source_path='ARTIFICIAL',source_sha256='FIXTURE',group_id='G',role='PRIOR_TRAIN',pair_id=str(i),surface_index=i,status='COMPLETE_UNFLAGGED',source_layer_agreement='EXACT_SOURCE_LAYER_AGREEMENT',child_unsandhied_values=[source],parent_FORM=target,child_analysis_ids=[i+1],child_source_line_ordinals=[i+1],parent_source_line_ordinal=i+1)

class TestCompleteBlockReadiness(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=Path(__file__).resolve().parents[1]/'literature/raw/E729/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea/vidyut-lipi/src/autogen_schemes.rs';cls.lexer=SoundLexer(parse_tables(p.read_text(encoding='utf8')))
    def assess(self,rows):return assess_block(rows,self.lexer)
    def test_identity(self):self.assertEqual(self.assess([row()])['disposition'],'READY_IDENTITY')
    def test_changed(self):self.assertEqual(self.assess([row(target='i')])['disposition'],'READY_CHANGED')
    def test_one_flag_rejects_entire_block(self):
        r=row(1);r['status']='COMPLETE_FLAGGED';self.assertEqual(self.assess([row(),r])['disposition'],'NOT_ALL_COMPLETE_UNFLAGGED')
    def test_flag_gate_precedes_unknown(self):
        r=row(source='🙂');r['status']='INCOMPLETE';self.assertNotIn('input_conversions',self.assess([r]))
    def test_layer_gate(self):
        r=row();r['source_layer_agreement']='DIFFERENT';self.assertEqual(self.assess([r])['disposition'],'SOURCE_LAYER_MISMATCH')
    def test_empty_child_list(self):
        r=row();r['child_unsandhied_values']=[];self.assertEqual(self.assess([r])['disposition'],'EMPTY_ORACLE_COMPONENT')
    def test_empty_child(self):self.assertEqual(self.assess([row(source='')])['disposition'],'EMPTY_ORACLE_COMPONENT')
    def test_empty_target(self):self.assertEqual(self.assess([row(target='')])['disposition'],'EMPTY_ORACLE_COMPONENT')
    def test_unknown_input(self):self.assertEqual(self.assess([row(source='🙂')])['disposition'],'NOT_CONVERTIBLE_INPUT')
    def test_unknown_target(self):self.assertEqual(self.assess([row(target='🙂')])['disposition'],'NOT_CONVERTIBLE_TARGET')
    def test_input_gate_before_target(self):self.assertNotIn('target_conversions',self.assess([row(source='🙂',target='🙂')]))
    def test_components_do_not_merge(self):
        r=row(target='ai');r['child_unsandhied_values']=['a','i'];a=self.assess([r]);self.assertEqual(a['concatenated_input_units'],['a','i']);self.assertEqual(a['concatenated_target_units'],['E']);self.assertEqual(a['disposition'],'READY_CHANGED')
    def test_parent_boundaries_preserved(self):self.assertEqual(self.assess([row(),row(1,source='i',target='i')])['concatenated_target_units'],['a','i'])
    def test_whitespace_not_dropped(self):self.assertEqual(self.assess([row(source='a i')])['disposition'],'NOT_CONVERTIBLE_INPUT')
    def test_normalization_not_added(self):self.assertEqual(self.assess([row(source='a\u0304')])['disposition'],'NOT_CONVERTIBLE_INPUT')
    def test_empty_block_rejected(self):
        with self.assertRaises(ValueError):self.assess([])
    def test_role_rejected(self):
        r=row();r['role']='FINAL'
        with self.assertRaises(ValueError):self.assess([r])
    def test_duplicate_ids_rejected(self):
        r=row(1);r['pair_id']='0'
        with self.assertRaises(ValueError):self.assess([row(),r])
    def test_noncontiguous_rejected(self):
        with self.assertRaises(ValueError):self.assess([row(1)])
    def test_mixed_group_rejected(self):
        r=row(1);r['group_id']='OTHER'
        with self.assertRaises(ValueError):self.assess([row(),r])
    def test_mixed_source_rejected(self):
        r=row(1);r['source_sha256']='OTHER'
        with self.assertRaises(ValueError):self.assess([row(),r])

if __name__=='__main__':unittest.main()
