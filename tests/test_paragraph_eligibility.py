import unittest
from src.corpus.paragraph_eligibility import classify
class Eligibility(unittest.TestCase):
 def test_plain(self):self.assertTrue(classify('عربي',[])['eligible'])
 def test_angle(self):self.assertEqual(classify('<x>',[])['reasons'],['literal_angle'])
 def test_square(self):self.assertEqual(classify('[x]',[])['reasons'],['literal_square'])
 def test_unbalanced(self):self.assertFalse(classify('x]',[])['eligible'])
 def test_annotation(self):self.assertEqual(classify('x',['add'])['reasons'],['explicit_annotation'])
 def test_overlap(self):self.assertEqual(len(classify('[<x>]',['add'])['reasons']),3)
 def test_empty(self):self.assertEqual(classify('',[])['characters'],0);self.assertTrue(classify('',[])['eligible'])
 def test_no_repair(self):self.assertEqual(classify('[x]]',[])['brackets'][']'],2)
if __name__=='__main__':unittest.main()
