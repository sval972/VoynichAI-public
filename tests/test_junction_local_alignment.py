import unittest
from copy import deepcopy
from src.statistics.junction_local_alignment import masks,align_masked,evaluate_pair
class JunctionLocalAlignmentTests(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(align_masked('ab','ab',[],[])['minimum_cost'],0);self.assertEqual(align_masked('ab','ac',[],[])['status'],'INCOMPATIBLE')
    def test_empty(self):self.assertEqual(align_masked('','',[],[])['minimum_path_count'],'1')
    def test_empty_insert(self):self.assertEqual(align_masked('','ab',[],[0])['minimum_cost'],2)
    def test_protected_core(self):self.assertEqual(align_masked('abcd','axcd',[0,3],[0,1,3,4])['status'],'INCOMPATIBLE')
    def test_gap_constraint(self):
        self.assertEqual(align_masked('ab','axb',[],[1])['minimum_cost'],1);self.assertEqual(align_masked('ab','axb',[],[0,2])['status'],'INCOMPATIBLE')
    def test_duplicate_letter_paths(self):self.assertEqual(align_masked('aa','a',[0,1],[0,1,2])['minimum_path_count'],'2')
    def test_swap_paths(self):
        r=align_masked('ab','ba',[0,1],[0,1,2]);self.assertEqual((r['minimum_cost'],r['minimum_path_count']),(2,'3'));self.assertEqual(r['witness'][0]['operation'],'SUBSTITUTE')
    def test_internal_mask(self):
        r=masks(['abcd','efgh'],'I1');self.assertEqual(r['character_indices'],[3,4]);self.assertEqual(r['insertion_gaps'],[3,4,5])
    def test_outer_mask(self):
        r=masks(['abcd','efgh'],'E2');self.assertEqual(r['character_indices'],[0,1,6,7]);self.assertEqual(r['protected_characters'],4)
    def test_singleton_internal_identity(self):self.assertEqual(masks(['abcd'],'I2')['character_indices'],[])
    def test_universal_support(self):self.assertTrue(masks(['ab'],'E1')['universal_output_support'])
    def test_censor_before_path(self):self.assertEqual(align_masked('aa','bb',[0,1],[0,1,2],8)['status'],'CENSORED')
    def test_invalid_coordinates(self):
        with self.assertRaises(ValueError):align_masked('a','b',[True],[0])
        with self.assertRaises(ValueError):align_masked('a','b',[],[2])
    def test_unicode_literal(self):
        r=align_masked('a\u0304','ā',[0,1],[0,1,2]);self.assertEqual(r['minimum_cost'],2)
    def test_bad_components(self):
        with self.assertRaises(ValueError):masks([''],'B1')
    def test_incomplete_and_protected(self):
        p=dict(pair_id='x',case=0,block_ordinal=0,group_id='g',surface_kind='TOKEN',source_layer_agreement='a',status='INCOMPLETE',role='PRIOR_TRAIN',complete_child_unsandhied=False,parent_FORM='x')
        before=deepcopy(p);r=evaluate_pair(p);self.assertEqual(r['models']['B2']['status'],'NOT_EVALUABLE');self.assertEqual(p,before)
        p['role']='PRIOR_VAL'
        with self.assertRaises(ValueError):evaluate_pair(p)
if __name__=='__main__':unittest.main()
