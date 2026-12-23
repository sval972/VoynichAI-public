import unittest,copy
from src.statistics.spacing_profile_robustness import frame,POLICIES
class FrameTests(unittest.TestCase):
    def fixture(self):
        rows=[dict(view='ZL|'+p,locus_id='f1r.1',folio_group='f1',page='f1r',split='train',tokens=ws) for p,ws in zip(POLICIES,[['a','b','a','a'],['ab','a','a']])];members={'ZL|'+p+'|spacing_matched':['f1r.1'] for p in POLICIES};scope=dict(group_folds={'f1':2},fit_groups={'2':['f2']},alphabet=['a','b']);split={'f1':dict(split='train',pages=['f1r'])};return rows,members,scope,split
    def test_variable_and_identical_and_unmapped_preserved(self):
        r,m,s,sp=self.fixture();a,e,z=frame(r,m,s,sp);self.assertEqual(len(a),1);self.assertEqual(a[0]['fold'],2);self.assertFalse(z['ready']);r[1]['tokens']=r[0]['tokens'];a,e,z=frame(r,m,s,sp);self.assertEqual(e[0]['reason'],'IDENTICAL_TOKENIZATION');s['group_folds']={};a,e,z=frame(r,m,s,sp);self.assertEqual(e[0]['reason'],'GROUP_OUTSIDE_ORIGINAL_QUERY_FRAME')
    def test_no_glyph_mismatch_or_target_drop(self):
        r,m,s,sp=self.fixture();r[1]['tokens']=['ab','a','b']
        with self.assertRaises(ValueError):frame(r,m,s,sp)
    def test_no_protected_or_fit_leakage(self):
        r,m,s,sp=self.fixture();r[0]['split']='validation'
        with self.assertRaises(ValueError):frame(r,m,s,sp)
        r[0]['split']='train';s['fit_groups']['2']=['f1']
        with self.assertRaises(ValueError):frame(r,m,s,sp)
    def test_duplicate_identity_refused(self):
        r,m,s,sp=self.fixture();r.append(r[0])
        with self.assertRaises(ValueError):frame(r,m,s,sp)
    def test_independent_frame_replay_including_exclusions(self):
        from tools.audit_E1152 import independent_frame
        r,m,s,sp=self.fixture();self.assertEqual(frame(r,m,s,sp),independent_frame(iter(r),m,s,sp));r[1]['tokens']=r[0]['tokens'];self.assertEqual(frame(r,m,s,sp),independent_frame(iter(r),m,s,sp));s['group_folds']={};self.assertEqual(frame(r,m,s,sp),independent_frame(iter(r),m,s,sp))
