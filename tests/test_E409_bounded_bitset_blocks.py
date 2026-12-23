import unittest
from tools.E409_bounded_bitset_blocks import solve,iter_segmentations
from tools.E406_prefix_free_blocks import segmentations,solve as old
class Bitset(unittest.TestCase):
    def test_streaming_order(self):self.assertEqual(list(iter_segmentations('xyxy',3)),segmentations('xyxy',3))
    def test_exact(self):
        for q,v,m in [(['xy','yx'],['AB','BA','A'],3),(['xx','y'],['AA','B'],2),(['\ue000x\ue001yz\ue000x'],['ABA'],3)]:self.assertEqual(solve(q,v,m)['result'],old(q,v,m))
    def test_root_cap(self):
        r=solve(['xy','yx'],['AB','BA'],3,root_visit_cap=1);self.assertEqual(r['result']['status'],'CENSORED');self.assertFalse(r['resource_accounting']['root_domains_complete']);self.assertFalse(r['result']['no_match_only_if_complete'])
    def test_work_cap(self):
        r=solve(['x','y'],['A','B'],3,compatibility_cap=1);self.assertEqual(r['result']['status'],'CENSORED');self.assertFalse(r['result']['unique_only_if_complete'])
    def test_time_cap(self):
        r=solve(['xy','yx'],['AB','BA'],3,seconds_cap=1e-12);self.assertEqual(r['result']['status'],'CENSORED');self.assertEqual(r['resource_accounting']['censor_reason'],'seconds')
    def test_callback(self):
        events=[];r=solve(['xy'],['AB'],3,progress=events.append);self.assertEqual(events[0]['root_domains'],r['result']['root_domains']);self.assertEqual(events[0]['phase'],'roots_complete')
    def test_malformed(self):
        for kwargs in [dict(root_visit_cap=True),dict(compatibility_cap=0),dict(seconds_cap=True)]:
            with self.assertRaises(ValueError):solve(['x'],['A'],**kwargs)
