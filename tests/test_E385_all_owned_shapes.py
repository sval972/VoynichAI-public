import unittest,copy
from tools.E385_all_owned_shapes import source_ledger,extract_templates
def fixture():
    cs=[dict(owner=0,component=dict(area=12,pixels=list(range(12)))),dict(owner=0,component=dict(area=2,pixels=[15,45])),dict(owner=None,component=dict(area=1,pixels=[100])),dict(owner=1,component=dict(area=12,pixels=list(range(300,312))))]
    return dict(connectivity=8,band_size=[30,20],all_global_components=cs),[dict(id='key_a'),dict(id='key_b')]
class WholeOwned(unittest.TestCase):
    def test_small_fragment(self):
        r,c=fixture();p=extract_templates(r,c);self.assertEqual(len(p['a']),14);self.assertIn((15,1),p['a'])
    def test_unknown_preserved(self):
        r,c=fixture();d=source_ledger(r,c);self.assertEqual(d['unknown_owner_components'][0]['pixels'],[100]);self.assertNotIn((10,3),extract_templates(r,c)['a'])
    def test_full_partition(self):
        r,c=fixture();d=source_ledger(r,c);self.assertEqual(len(d['all_foreground_pixels']),27);self.assertEqual(d['entries'][0]['small_pixels'],2);self.assertEqual(d['entries'][0]['small_component_indices'],[1])
    def test_overlap_refused(self):
        r,c=fixture();r['all_global_components'][2]['component']['pixels']=[0]
        with self.assertRaises(ValueError):extract_templates(r,c)
    def test_outside_refused(self):
        r,c=fixture();r['all_global_components'][2]['component']['pixels']=[600]
        with self.assertRaises(ValueError):extract_templates(r,c)
    def test_missing_major_refused(self):
        r,c=fixture();r['all_global_components'].pop()
        with self.assertRaises(ValueError):extract_templates(r,c)
    def test_duplicate_labels(self):
        r,c=fixture();c[1]['id']='key_a'
        with self.assertRaises(ValueError):extract_templates(r,c)
    def test_wrong_connectivity(self):
        r,c=fixture();r['connectivity']=4
        with self.assertRaises(ValueError):extract_templates(r,c)
