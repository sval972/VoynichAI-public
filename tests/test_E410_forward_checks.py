import unittest
from tools.E410_forward_checks import checked_key,validate_solution,validate_root
class Forward(unittest.TestCase):
    def test_truth(self):
        s=dict(key=[['aa','A'],['b','B']],segmentations=[['aa','b','aa']],plaintext_words=['ABA']);self.assertEqual(validate_solution(s,['aabaa'],{'ABA'}),('ABA',))
    def test_prefix_refuse(self):
        with self.assertRaises(ValueError):checked_key([['a','A'],['ab','B']])
    def test_injective_refuse(self):
        with self.assertRaises(ValueError):checked_key([['a','A'],['b','A']])
    def test_wrong_parse(self):
        with self.assertRaises(ValueError):validate_solution(dict(key=[['a','A']],segmentations=[['a']],plaintext_words=['A']),['aa'],{'A'})
    def test_wrong_word(self):
        with self.assertRaises(ValueError):validate_solution(dict(key=[['a','A']],segmentations=[['a']],plaintext_words=['B']),['a'],{'B'})
    def test_unused_key(self):
        with self.assertRaises(ValueError):validate_solution(dict(key=[['a','A'],['b','B']],segmentations=[['a']],plaintext_words=['A']),['a'],{'A'})
    def test_root(self):self.assertEqual(validate_root(dict(key=[['xy','A']],units=['xy','xy'],plaintext='AA'),'xyxy',{'AA'}),(('xy','xy'),'AA'))
