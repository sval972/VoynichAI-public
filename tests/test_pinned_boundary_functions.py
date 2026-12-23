from pathlib import Path
import unittest,json
from src.statistics.pinned_boundary_functions import PinnedBoundaryHarness
class PinnedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.h=PinnedBoundaryHarness(Path('data/raw/external_methods/LR092/files'),json.loads(Path('data/metadata/E710_selected_definitions.json').read_text(encoding='utf8'))['definitions'])
    def setUp(self):self.h.memory.clear();self.h.opens.clear();self.h.exists.clear()
    def test_longest(self):self.assertEqual(self.h.tokenizer(['U','UV','V'])('UV'),['UV'])
    def test_fallback(self):self.assertEqual(self.h.tokenizer(['UV'])('UXV'),['U','X','V'])
    def test_empty_inventory(self):self.assertEqual(self.h.tokenizer([])('UV'),['U','V'])
    def test_empty_token_blocked(self):
        with self.assertRaises(ValueError):self.h.tokenizer([''])
    def test_empty_mi(self):self.assertEqual(self.h.analysis['_boundary_mi']([]),0)
    def test_cross_sentence(self):self.assertEqual(self.h.analysis['_boundary_mi']([[['U']],[['V']]]),0)
    def test_mi_one(self):self.assertAlmostEqual(self.h.analysis['_boundary_mi']([[['U','X'],['V','Y'],['U','Z']]]),1)
    def test_es(self):self.assertEqual(self.h.analysis['end_start_pct_fast']([[['U','V']]*4]),100)
    def test_bilat_99(self):self.assertEqual(self.h.analysis['bilateral_extremity_fast']([[['U','V']]*99]),(0,0))
    def test_bilat_100(self):self.assertEqual(self.h.analysis['bilateral_extremity_fast']([[['U','V']]*100]),(1,1))
    def test_shape_insufficient(self):self.assertEqual(self.h.analysis['zipfian_boundary_test_fast']([[['U'],['V']]])[2],'insufficient')
    def test_shape_flat(self):self.assertEqual(self.h.analysis['zipfian_boundary_test_fast']([[['U'],['V'],['W']]])[2],'Plateau')
    def test_shape_intermediate_gate(self):
        agg=dict(es_pct_mean=65,mi_orig_mean=.25,bilat_frac=1,shape='Intermediate');ref=dict(es_pct=65,mi_orig=.25,shape='Zipfian',bilat_full=1);self.assertTrue(self.h.analysis['joint_profile_match'](agg,ref)[0]['Shape'])
    def test_mi_gate_difference(self):
        agg=dict(es_pct_mean=65,mi_orig_mean=1,bilat_frac=1,shape='Zipfian');ref=dict(es_pct=65,mi_orig=.25,shape='Zipfian',bilat_full=1);self.assertTrue(self.h.analysis['joint_profile_match'](agg,ref)[0]['MI']);self.assertFalse(self.h.verifier['compute_adaptive_checks'](agg,1,ref)[0]['MI'])
    def test_bilat_path_difference(self):
        agg=dict(es_pct_mean=65,mi_orig_mean=.25,bilat_frac=0,shape='Zipfian');ref=dict(es_pct=65,mi_orig=.25,shape='Zipfian',bilat_full=1);self.assertFalse(self.h.analysis['joint_profile_match'](agg,ref)[0]['Bilat']);self.assertTrue(self.h.verifier['compute_adaptive_checks'](agg,1,ref)[0]['Bilat'])
    def test_parser_transform(self):
        self.h.memory['fixture']='<f999r>\n<f999r.P.1;Q> abc?def ghi,jkl x\n';r,_=self.h.analysis['parse_manuscript']('fixture');self.assertEqual(r,{'f999r':[['abcdef','ghijkl']]})
    def test_parser_missing_real_file(self):
        with self.assertRaises(PermissionError):self.h.analysis['parse_manuscript']('not_in_memory')
    def test_cache_hit(self):
        cache={'A':{'bilat_full':1,'fixture':'only'},'B':{}};self.h.memory['synthetic_cache.json']=json.dumps(cache);self.assertEqual(self.h.analysis['load_or_calibrate']('different_source',None,3,7),cache)
    def test_verifier_cache_hit(self):
        cache={'A':{'bilat_full':1},'B':{}};self.h.memory['synthetic_cache.json']=json.dumps(cache);self.assertEqual(self.h.verifier['load_or_calibrate']('unread_source',9,1),cache)
    def test_calibration_blocked(self):
        with self.assertRaises(PermissionError):self.h.verifier['load_or_calibrate']('unread_source',1,1,force=True)
