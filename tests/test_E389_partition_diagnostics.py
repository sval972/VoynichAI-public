import unittest
from tools.E389_partition_diagnostics import partition,quality
class PartitionFixtures(unittest.TestCase):
    def test_truth(self):self.assertTrue(partition([(0,0),(2,0)],[{'span':[0,1]},{'span':[2,3]}],[(0,1,'a'),(2,3,'b')])['same_as_source_ownership'])
    def test_ordinal_repeat(self):self.assertEqual(partition([(0,0),(1,0),(2,0)],[{'span':[0,2]},{'span':[2,3]}],[(0,1,'a'),(1,3,'a')])['reassigned_pixel_ids'],[1])
    def test_overlap(self):
        with self.assertRaises(ValueError):partition([(0,0),(1,0)],[{'span':[0,2]}],[(0,2,'a'),(1,2,'b')])
    def test_incomplete(self):
        with self.assertRaises(ValueError):partition([(0,0),(1,0)],[{'span':[0,2]}],[(0,1,'a')])
    def test_empty_unit(self):
        with self.assertRaises(ValueError):partition([(0,0)],[{'span':[0,1]}],[(0,1,'a'),(1,2,'b')])
    def test_different_word_still_membership(self):self.assertTrue(partition([(0,0)],[{'span':[0,1]}],[(0,1,'b')])['same_as_source_ownership'])
    def test_exact_quality(self):
        r=quality([[2,3],[5,6]]);self.assertEqual(r['sum'],[3,2]);self.assertEqual(r['mean'],[3,4]);self.assertEqual(r['minimum'],[2,3])
