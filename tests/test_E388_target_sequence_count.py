import unittest
from tools.E388_target_sequence_count import count
class TargetCountFixtures(unittest.TestCase):
    def test_unique_order_repeat(self):
        e=[(0,1,'b'),(1,2,'a'),(2,3,'a')];self.assertEqual(count(3,e,['b','a','a']),1);self.assertEqual(count(3,e,['a','a','b']),0)
    def test_null(self):self.assertEqual(count(2,[(0,1,None),(1,2,'a')],['a']),1)
    def test_atomic(self):self.assertEqual(count(1,[(0,1,'ab')],['ab']),1);self.assertEqual(count(1,[(0,1,'ab')],['a','b']),0)
    def test_parallel(self):
        e=[(0,1,'a'),(0,1,'b')];self.assertEqual(count(1,e,['a']),1);self.assertEqual(count(1,e,['b']),1)
    def test_two_partitions(self):self.assertEqual(count(2,[(0,1,None),(1,2,'a'),(0,2,'a')],['a']),2)
    def test_no_path(self):self.assertEqual(count(2,[(0,1,'a')],['a']),0)
    def test_empty(self):self.assertEqual(count(0,[],[]),1);self.assertEqual(count(1,[(0,1,None)],[]),1)
    def test_invalid(self):
        for t in ['ab',[None],[''],[1]]:
            with self.assertRaises(ValueError):count(1,[(0,1,'a')],t)
        with self.assertRaises(ValueError):count(1,[(1,0,'a')],[])
    def test_impossible_length(self):self.assertEqual(count(1,[(0,1,'a')],['a','a']),0)
    def test_large(self):
        e=[(i,i+1,s) for i in range(100) for s in ('a','b')];self.assertEqual(count(100,e,['a']*100),1);self.assertEqual(count(100,e,[]),0)
