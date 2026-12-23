import unittest
from tools.E393_shared_ink import compose_pair,split_obstruction
class SharedInkTests(unittest.TestCase):
    def test_union_shared_pixel(self):
        d=compose_pair([[(0,0),(1,0)],[(0,0),(1,0)]],1)
        self.assertEqual(d['points'],[[0,0],[1,0],[2,0]]);self.assertEqual(d['shared_pixels'],[[1,0]]);self.assertFalse(split_obstruction(d['layers'])['exclusive_pixel_ownership_possible'])
    def test_shared_columns_without_pixel(self):
        d=compose_pair([[(0,0),(1,1)],[(0,0),(1,0)]],1)
        self.assertEqual(d['shared_pixels'],[]);s=split_obstruction(d['layers']);self.assertFalse(s['exclusive_column_split_possible']);self.assertTrue(s['exclusive_pixel_ownership_possible'])
    def test_source_offsets(self):
        d=compose_pair([[(10,9),(12,11)],[(30,20),(32,21)]],2)
        self.assertEqual(d['placements'][1]['offset'],[1,0]);self.assertEqual(d['layers'][1],[[1,0],[3,1]]);self.assertEqual(d['placements'][0]['source_origin'],[10,9])
    def test_separated_split(self):
        self.assertTrue(split_obstruction([[(0,0),(1,0)],[(2,0),(3,0)]])['exclusive_column_split_possible'])
    def test_duplicate(self):
        with self.assertRaises(ValueError):compose_pair([[(0,0),(0,0)],[(0,0),(1,0)]],1)
    def test_bad_overlap(self):
        for k in [0,-1,True,2]:
            with self.assertRaises(ValueError):compose_pair([[(0,0),(1,0)],[(0,0),(1,0)]],k)
    def test_empty(self):
        with self.assertRaises(ValueError):compose_pair([[],[(0,0),(1,0)]],1)
    def test_no_merge_source_ids(self):
        d=compose_pair([[(0,0),(2,0)],[(0,0),(2,0)]],2);self.assertEqual(sum(map(len,d['layers'])),4);self.assertEqual(len(d['points']),4)
if __name__=='__main__':unittest.main()
