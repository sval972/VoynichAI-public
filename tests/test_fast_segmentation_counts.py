import unittest,copy,itertools
from src.statistics.joint_stream_key_fast_counts import segmentation_counts_by_lengths
from src.statistics.joint_stream_key import segmentations
class Tests(unittest.TestCase):
    def test_empty(self):self.assertEqual(segmentation_counts_by_lengths('',['A']),dict(count=0,boundary_witnesses=[]))
    def test_empty_dictionary(self):self.assertEqual(segmentation_counts_by_lengths('A',[])['count'],0)
    def test_prefix(self):self.assertEqual(segmentation_counts_by_lengths('AB',['A','AB']),segmentations('AB',['A','AB']))
    def test_inside_chunk(self):self.assertEqual(segmentation_counts_by_lengths('AB',['A','B']),dict(count=1,boundary_witnesses=[[1,2]]))
    def test_multiple(self):self.assertEqual(segmentation_counts_by_lengths('AAA',['A','AA'])['count'],3)
    def test_unicode(self):self.assertEqual(segmentation_counts_by_lengths('λλλ',['λ','λλ']),segmentations('λλλ',['λ','λλ']))
    def test_big_integer(self):
        r=segmentation_counts_by_lengths('A'*100,['A','AA']);self.assertGreater(r['count'],2**64);self.assertEqual(r,segmentations('A'*100,['A','AA']))
    def test_small_exhaustive(self):
        for n in range(9):
            for chars in itertools.product('AB',repeat=n):
                s=''.join(chars);self.assertEqual(segmentation_counts_by_lengths(s,['A','B','AB','AA','BAA']),segmentations(s,['A','B','AB','AA','BAA']))
    def test_immutability(self):
        words=['AB','A','B'];old=copy.deepcopy(words);segmentation_counts_by_lengths('ABAB',words);self.assertEqual(words,old)
    def test_invalid_empty_word(self):
        with self.assertRaises(ValueError):segmentation_counts_by_lengths('A',[''])
