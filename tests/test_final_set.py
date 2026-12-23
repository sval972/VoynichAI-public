import unittest
from src.statistics.final_set import graph,enumerate_sets,violations,cipher_bags
class FinalSetTests(unittest.TestCase):
 def test_repetition(self):self.assertEqual(graph([dict(counts=[[0,2],[1,1]],weight=1)],2)['eligible'],[1])
 def test_conflict(self):self.assertEqual(enumerate_sets(graph([dict(counts=[[0,1],[1,1]],weight=1)],2),2),[])
 def test_absent(self):self.assertEqual(graph([dict(counts=[[0,1]],weight=1)],3)['eligible'],[0])
 def test_cardinality(self):self.assertEqual(enumerate_sets(graph([dict(counts=[[i,1]],weight=1) for i in range(4)],4),3),[[0,1,2],[0,1,3],[0,2,3],[1,2,3]])
 def test_weighted(self):self.assertEqual(violations([dict(counts=[[0,2]],weight=7)],[0])['violating_occurrences'],7)
 def test_missing(self):self.assertEqual(violations([dict(counts=[[0,1]],weight=1)],[1])['missing_members'],[1])
 def test_anagram(self):self.assertEqual(cipher_bags([dict(ciphertext='\ue000\ue001'),dict(ciphertext='\ue001\ue000')]),[dict(counts=[[0,1],[1,1]],weight=2)])
 def test_zero_solution(self):self.assertEqual(enumerate_sets(graph([],7)),[])
